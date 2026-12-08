import tempfile, unittest, json, hashlib, threading, http.client
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from bgm_candidates import make_plan, acquire, state, header, tracks, collect_candidates, export_track_csv
from scsp_download import real_name
from decode_bank import decode
from test_concurrent_download import Server
import target_download as td
import download_transport as transport

class CandidateTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name);self.dest=self.root/'dest';self.local=self.root/'local';self.entries=[]
        self.index=dict(schema=1,game_version='test',resource_version='test',entries=self.entries)
    def entry(self,name,typ,kind,data):
        e=dict(name=name,type=typ,resource_type=kind,size=len(data),checksum=len(self.entries)+1,label_crc=2,seed=0,contents=[],content_addresses=[],dependencies=[],id='root/'+name,sha256=hashlib.sha256(data).hexdigest());e['file']=real_name(e);self.entries.append(e);return e
    def put(self,e,data,root=None):
        p=td.dest_path(root or self.local,e);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
    def test_plan_and_local_skip(self):
        raw=b'opaque';e=self.entry('masterdata.bytes','bytes',66,raw);self.put(e,raw)
        img=b'pad!UnityFS\0demo';f=self.entry('music_type_icon_2.png','png',1,img)
        p,_=make_plan(self.index,self.dest,[self.local]);self.assertEqual((p['missing'],p['existing'],p['bytes']),(1,1,len(img)));self.assertEqual(state(self.local,e),'existing')
    def test_conflict_hash_and_signature(self):
        e=self.entry('musicselection.spriteatlas','spriteatlas',1,b'pad!UnityFS\0demo');self.put(e,b'X'*e['size']);self.assertEqual(state(self.local,e),'conflict')
        with self.assertRaises(ValueError):header(e,b'not unity')
    def test_raw_export_without_decode(self):
        raw=b'opaque';e=self.entry('masterdata.bytes','bytes',66,raw);p=self.put(e,raw);_,r=make_plan(self.index,self.dest);out=self.root/'out'
        collect_candidates(r,[self.local],out,self.root/'absent.exe',lambda x:None,threading.Event());self.assertEqual((out/'master-raw/masterdata.bytes').read_bytes(),raw);self.assertEqual(p.read_bytes(),raw)
    def test_direct_png_export(self):
        raw=b'pad!\x89PNG\r\n\x1a\nmock';e=self.entry('music_type_icon_2.png','png',1,raw);self.put(e,raw);_,r=make_plan(self.index,self.dest);out=self.root/'out';collect_candidates(r,[self.local],out,self.root/'absent.exe',lambda x:None,threading.Event());self.assertEqual((out/'preview'/(e['file']+'.png')).read_bytes(),raw[4:]);self.assertEqual(r['candidates'][0]['local_status'],'exported_for_inspection')
    def test_download_loopback(self):
        server=Server();server.payload=b'pad!UnityFS\0'+b'x'*270000;threading.Thread(target=server.serve_forever,daemon=True).start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        for name,typ in [('musicselection.spriteatlas','spriteatlas'),('runwaybgmsettingpopupview.prefab','prefab'),('music_type_icon_2.png','png'),('music_type_icon_3.png','png')]:self.entry(name,typ,1,server.payload)
        p,_=make_plan(self.index,self.dest);base=f'https://127.0.0.1:{server.server_port}/r'
        with patch.object(td.core,'CDN',base),patch.object(td,'create_transport',lambda _:transport.DirectTransport(base,connection_factory=http.client.HTTPConnection)):
            r=acquire(self.index,self.dest,[],p,lambda x:None,threading.Event());self.assertEqual(r['downloaded'],4);self.assertEqual(server.peak,4)
        self.assertEqual(make_plan(self.index,self.dest)[0]['missing'],0);self.assertFalse(list(self.dest.rglob('*.part')))
    def test_confirmation_change(self):
        self.entry('masterdata.bytes','bytes',66,b'opaque');p,_=make_plan(self.index,self.dest);p['bytes']+=1
        with self.assertRaises(ValueError):acquire(self.index,self.dest,[],p,lambda x:None,threading.Event())
        self.assertFalse(self.dest.exists())
    def test_overlap(self):
        self.entry('masterdata.bytes','bytes',66,b'opaque');p,_=make_plan(self.index,self.dest)
        with self.assertRaises(ValueError):acquire(self.index,self.dest,[self.root],p,lambda x:None,threading.Event())
    def test_track_identity(self):
        a=self.entry('bgm_adv.acb','acb',64,b'@UTF');b=self.entry('bgm_adv.awb','awb',64,b'AFS2');r=dict(state='complete',all_tracks_requested=True,game_version='test',resource_version='test',banks=[dict(code='bgm_adv',entries=[a,b],probes=[dict(source='bgm_adv.acb',tracks=[dict(subsong=1,name='same')]),dict(source='bgm_adv.awb',tracks=[dict(subsong=1,name='same'),dict(subsong=2,name=None)])])]);items=tracks(r,self.index);self.assertEqual([(t['kind'],t['subsong']) for t in items],[('acb',1),('awb',1),('awb',2)]);self.assertIn('AWB 2',items[2]['name']);export_track_csv(items,self.root/'tracks.csv');self.assertEqual(len((self.root/'tracks.csv').read_text(encoding='utf-8-sig').splitlines()),4);r['resource_version']='wrong'
        with self.assertRaises(ValueError):tracks(r,self.index)
    def test_explicit_acb_no_fallback(self):
        a=self.root/'a.acb';a.write_bytes(b'@UTF');a.with_suffix('.awb').write_bytes(b'AFS2');exe=self.root/'decoder.exe';exe.touch();calls=[]
        def run(exe,args):calls.append(Path(args[-1]).suffix);return SimpleNamespace(returncode=1,stdout='',stderr='failure')
        with self.assertRaises(ValueError):decode(exe,a,1,self.root/'a.wav',self.root/'report.json',run=run,allow_fallback=False)
        self.assertEqual(calls,['.acb','.acb'])
