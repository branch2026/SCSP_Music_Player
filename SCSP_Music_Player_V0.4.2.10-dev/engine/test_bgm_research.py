import json, tempfile, unittest, threading
from pathlib import Path
from types import SimpleNamespace
from scsp_download import real_name
from bgm_research import inspect, run_research, probe_banks

class ResearchTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);(self.root/'D').mkdir();self.entries=[]
        self.a=self.add('bgm_adv.acb',b'@UTFmock','acb');self.b=self.add('bgm_adv.awb',b'AFS2mock','awb')
        self.icon=self.add('music_type_icon_2.png',b'UnityFS\0mock','png')
        self.ui=self.add('runwaybgmsettingpopupview.prefab',b'UnityFS\0mock','prefab',dependencies=['music_type_icon_2.png','other.png'])
        self.atlas=self.add('other.spriteatlas',b'UnityFS\0mock','spriteatlas',contents=['other.png','bgm_adv_cover.png'])
        self.add('bgmodel_01.png',b'irrelevant','png')
        self.index=dict(schema=1,game_version='test',resource_version='test',entries=self.entries)
    def add(self,name,data,typ,**kw):
        e=dict(name=name,type=typ,id='root/'+name,size=len(data),resource_type=0,checksum=len(self.entries)+1,label_crc=2,seed=0,contents=[],content_addresses=[],dependencies=[]);e.update(kw);e['file']=real_name(e);self.entries.append(e)
        p=self.root/'D'/e['file'][:2]/e['file'];p.parent.mkdir(exist_ok=True);p.write_bytes(data);return e
    def test_index_evidence(self):
        r=inspect(self.index);self.assertEqual(r['counts']['bgm_groups'],1);self.assertEqual(r['counts']['direct_name_hits'],1);self.assertEqual(r['direct_image_hits'][0]['entry_id'],self.atlas['id']);self.assertEqual(r['ui_dependencies'][1]['embedded_owners'],[self.atlas['id']]);self.assertNotIn('bgmodel_01.png',[c['entry']['name'] for c in r['candidates']])
    def test_export_read_only(self):
        p=self.root/'index.json';p.write_text(json.dumps(self.index));before={x:x.read_bytes() for x in (self.root/'D').rglob('*') if x.is_file()};out=run_research(p,[self.root],self.root/'out',export=True,progress=lambda s:None);r=json.loads((out/'BGM_research.json').read_text());self.assertEqual(r['state'],'complete');self.assertEqual(len(list((out/'candidate-assets').glob('*'))),3);self.assertTrue((out/'BGM_research.md').is_file());self.assertEqual(before,{x:x.read_bytes() for x in before})
    def test_probe_independent_ordinals(self):
        r=inspect(self.index);out=self.root/'probe';out.mkdir();calls=[]
        def fake(exe,args):
            f=Path(args[-1]);self.assertTrue(f.with_suffix('.acb').is_file());self.assertTrue(f.with_suffix('.awb').is_file());calls.append((f.suffix,args[3]));return SimpleNamespace(returncode=0,stdout=json.dumps(dict(streamInfo=dict(total=2 if f.suffix=='.acb' else 3,name='internal'),sampleRate=48000,numberOfSamples=48000)),stderr='')
        probe_banks(r,[self.root],self.root/'fake.exe',out,lambda s:None,threading.Event(),True,fake)
        g=r['banks'][0];self.assertEqual([p['reported_total'] for p in g['probes']],[2,3]);self.assertEqual(len(calls),5);self.assertTrue(all(p['complete'] for p in g['probes']));self.assertFalse(list(out.glob('bank-*')))
    def test_missing_no_probe(self):
        r=inspect(self.index);p=self.root/'D'/self.b['file'][:2]/self.b['file'];p.unlink();out=self.root/'probe';out.mkdir();probe_banks(r,[self.root],None,out,lambda s:None,threading.Event(),run=lambda *a:self.fail('must not probe'));self.assertEqual(r['banks'][0]['probe_status'],'missing')
    def test_cancellation(self):
        r=inspect(self.index);stop=threading.Event();stop.set();probe_banks(r,[self.root],None,self.root,lambda s:None,stop,run=lambda *a:self.fail('must not probe'));self.assertNotIn('probes',r['banks'][0])
    def test_invalid_index(self):
        with self.assertRaises(ValueError):inspect({})
