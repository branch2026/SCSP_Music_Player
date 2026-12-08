"""Offline tests: synthetic audio/cover signatures, no game payloads or live CDN requests."""
import unittest, tempfile, hashlib, json, subprocess, sys, io
from pathlib import Path
from unittest.mock import patch
import target_download as d
import scsp_download as core
from music_index import build, prepare

class TargetTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'independent';self.game=self.base/'game';self.game.mkdir()
        self.blobs={};self.index=dict(schema=1,game_version='mock',resource_version='mock',entries=[])
        self.a=self.add('001_demo.acb',b'@UTFmock audio','acb',64)
        self.b=self.add('001_demo.awb',b'AFS2mock sidecar','awb',64)
        self.c=self.add('music_jacket_1.png',b'1234UnityFS\0mock cover','png',1)
        self.a2=self.add('002_other.acb',b'@UTFmock other','acb',64)
        self.c2=self.add('music_jacket_2.png',b'1234UnityFS\0mock other cover','png',1)
        self.add('voice_123.acb',b'@UTFvoice','acb',64)
    def add(self,name,data,kind,rt):
        e=dict(id='root/'+name,name=name,type=kind,size=len(data),checksum=123,seed=0,label_crc=core.crc64(name.encode()),resource_type=rt,contents=[],sha256=hashlib.sha256(data).hexdigest())
        e['file']=core.real_name(e);self.index['entries'].append(e);self.blobs[e['file']]=data;return e
    def plan(self,**kw): return d.plan(self.index,self.root,**kw)
    def download(self,p):return d.execute(p,self.root,lambda _:None,lambda e,_:self.blobs[e['file']])
    def test_plan_all_and_one(self):
        p=self.plan();self.assertEqual((p['songs'],p['files'],p['missing'],p['sha256']),(2,5,5,5));self.assertEqual(p['bytes'],sum(e['size'] for e in [self.a,self.b,self.c,self.a2,self.c2]));self.assertFalse(self.root.exists())
        p=self.plan(one=True);self.assertEqual((p['songs'],p['files']),(1,3));self.assertEqual(p['groups'][0]['code'],'001_demo')
        self.assertEqual(self.plan(code='002_other')['files'],2)
    def test_download_skip_and_roundtrip(self):
        result=self.download(self.plan(one=True));self.assertEqual(result['downloaded'],3);self.assertTrue(d.marked(self.root));self.assertEqual(d.root_path(str(self.root),str(self.root)),self.root)
        p=self.plan();self.assertEqual((p['existing'],p['missing']),(3,2));self.assertEqual(self.plan(one=True)['groups'][0]['code'],'002_other')
        self.assertEqual(self.download(p)['downloaded'],2);self.assertEqual(self.download(self.plan())['skipped'],5)
        self.assertFalse(list(self.root.rglob('*.part')))
        songs,report=build(self.root,self.index,None,self.base/'cache');self.assertEqual(len(songs),2);self.assertEqual(report['counts']['cover_located'],2)
        req=self.base/'request.json';req.write_text(json.dumps(songs[0]));target=prepare(req,self.base/'prepared');self.assertEqual(target.read_bytes(),self.blobs[self.a['file']]);self.assertEqual(target.with_suffix('.awb').read_bytes(),self.blobs[self.b['file']])
    def test_conflict_no_overwrite(self):
        self.download(self.plan(one=True));path=d.dest_path(self.root,self.a);path.write_bytes(b'X'*self.a['size']);p=self.plan();self.assertEqual(p['conflict'],1)
        with self.assertRaises(ValueError):self.download(p)
        self.assertEqual(path.read_bytes(),b'X'*self.a['size'])
    def test_bad_payload_and_no_partial_final(self):
        p=self.plan(one=True);res=d.execute(p,self.root,lambda _:None,lambda e,_:b'bad');self.assertEqual((res['failed'],res['downloaded'],res['remaining']),(1,0,2));self.assertFalse(d.dest_path(self.root,self.a).exists())
    def test_no_sha_header_only(self):
        self.a.pop('sha256');d.valid_content(self.a,self.blobs[self.a['file']]);
        with self.assertRaises(ValueError):d.valid_content(self.a,b'X'*self.a['size'])
        # Same-length, same-header corruption is not detectable without a content hash.
        d.valid_content(self.a,b'@UTF'+b'X'*(self.a['size']-4))
    def test_root_protection(self):
        self.assertEqual(d.root_path(str(self.root),str(self.game)),self.root)
        for candidate in (self.game,self.game/'nested',self.base):
            with self.assertRaises(ValueError):d.root_path(str(candidate),str(self.game))
        self.root.mkdir();(self.root/'existing.txt').write_text('keep')
        with self.assertRaises(ValueError):d.root_path(str(self.root),str(self.game))
        self.assertEqual((self.root/'existing.txt').read_text(),'keep')
    def test_symlink_rejected(self):
        try:self.root.symlink_to(self.game,target_is_directory=True)
        except (OSError,NotImplementedError):self.skipTest('symlink unavailable')
        with self.assertRaises(ValueError):d.root_path(str(self.root),str(self.game))
    def test_ambiguous_and_invalid_key(self):
        self.index['entries'].append(dict(self.c,id='root/duplicate'))
        p=self.plan();self.assertEqual(p['songs'],1);self.assertEqual(p['issues'][0]['code'],'001_demo')
        self.index['entries'].pop();self.a['file']='A'*26
        self.assertEqual(self.plan()['songs'],1)
    def test_preview_fingerprint_and_changed_index(self):
        file=self.base/'index.json';file.write_text(json.dumps(self.index));cmd=[sys.executable,str(Path(d.__file__)), 'plan','--index',str(file),'--dest',str(self.root),'--game-root',str(self.game),'--one']
        output=subprocess.run(cmd,check=True,capture_output=True,text=True);p=json.loads(output.stdout);self.assertFalse(self.root.exists())
        self.index['game_version']='changed';file.write_text(json.dumps(self.index));cmd[2]='download';cmd+=['--expected',p['fingerprint']]
        result=subprocess.run(cmd,capture_output=True,text=True);self.assertNotEqual(result.returncode,0);self.assertFalse(self.root.exists())
    def test_fetch_fixed_url_and_no_redirect(self):
        class Opener:
            def open(s,url,timeout):
                self.assertEqual(url,core.CDN+'/'+self.a['file'][:2]+'/'+self.a['file']);self.assertEqual(timeout,20);return io.BytesIO(self.blobs[self.a['file']])
        with patch.object(d.urllib.request,'build_opener',return_value=Opener()):self.assertEqual(d.fetch(self.a,lambda _:None),self.blobs[self.a['file']])
        self.assertIsNone(d.NoRedirect().redirect_request(None,None,302,'',{},'https://other.invalid/'))
    def test_network_retry_and_access_denial(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        op=Mock();op.open.side_effect=[HTTPError('https://example.invalid',503,'busy',{},None),io.BytesIO(self.blobs[self.a['file']])]
        with patch.object(d.urllib.request,'build_opener',return_value=op),patch.object(d.time,'sleep') as sleep:
            self.assertEqual(d.fetch(self.a,lambda _:None),self.blobs[self.a['file']]);self.assertEqual(op.open.call_count,2);sleep.assert_called_once()
        op.reset_mock();op.open.side_effect=HTTPError('https://example.invalid',403,'denied',{},None)
        with patch.object(d.urllib.request,'build_opener',return_value=op),patch.object(d.time,'sleep') as sleep:
            with self.assertRaisesRegex(ValueError,'HTTP 403'):d.fetch(self.a,lambda _:None)
            self.assertEqual(op.open.call_count,1);sleep.assert_not_called()
    def test_publish_no_clobber(self):
        self.download(self.plan(one=True));path=d.dest_path(self.root,self.a);original=path.read_bytes()
        with self.assertRaises(OSError):d.publish(self.root,self.a,original)
        self.assertEqual(path.read_bytes(),original);self.assertFalse(list(self.root.rglob('*.part')))
    def put(self,root,e,data=None):
        path=d.dest_path(root,e);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(self.blobs[e['file']] if data is None else data);return path
    def test_categories(self):
        p=self.plan(categories=['audio']);self.assertEqual((p['songs'],p['files']),(2,3));self.assertTrue(all(r['entry']['type'] in ('acb','awb') for r in p['rows']))
        p=self.plan(categories=['cover']);self.assertEqual((p['songs'],p['files']),(2,2));self.assertTrue(all(r['entry']['type']=='png' for r in p['rows']))
        with self.assertRaises(ValueError):self.plan(categories=[])
    def test_merge_split_group_and_prepare(self):
        ap=self.put(self.game,self.a);bp=self.put(self.root,self.b);cp=self.put(self.root,self.c);self.put(self.root,self.a);self.put(self.root,self.a2);self.put(self.game,self.c2)
        songs,r=build(self.game,self.index,None,self.base/'cache',extra_root=self.root)
        self.assertEqual(len(songs),2);self.assertEqual(r['counts']['cover_located'],2);self.assertEqual(songs[0]['Audio'],str(ap));self.assertEqual(songs[0]['CompanionAudio'],str(bp));self.assertEqual(r['details'][0]['cover_path'],str(cp))
        req=self.base/'request.json';req.write_text(json.dumps(songs[0]));target=prepare(req,self.base/'prepared');self.assertEqual(target.read_bytes(),self.blobs[self.a['file']]);self.assertEqual(target.with_suffix('.awb').read_bytes(),self.blobs[self.b['file']])
        only,r=build('',self.index,None,self.base/'cache',extra_root=self.root);self.assertEqual(len(only),2)
        same,r=build(self.root,self.index,None,self.base/'cache',extra_root=self.root);self.assertEqual(len(same),2);self.assertEqual(len(r['resource_roots']),1)
        ap.write_bytes(b'bad');songs,_=build(self.game,self.index,None,self.base/'cache',extra_root=self.root);self.assertEqual(songs[0]['Audio'],str(d.dest_path(self.root,self.a)))
    def test_skip_local_and_download_only_missing(self):
        self.put(self.game,self.a);self.put(self.game,self.b)
        p=self.plan(one=True,local=self.game);self.assertEqual((p['files'],p['missing'],p['local_existing']),(3,1,2))
        requested=[];progress=[]
        def fetch(e,_): requested.append(e['name']);return self.blobs[e['file']]
        r=d.execute(p,self.root,progress.append,fetch,local=self.game)
        self.assertEqual((r['downloaded'],r['skipped']),(1,2));self.assertEqual(requested,[self.c['name']]);self.assertFalse(d.dest_path(self.root,self.a).exists());self.assertTrue(any(line.startswith('PROGRESS 3 3 ') for line in progress))
        songs,r=build(self.game,self.index,None,self.base/'cache',extra_root=self.root);self.assertEqual(len(songs),1);self.assertEqual(r['counts']['cover_located'],1)
    def test_local_corrupt_replaced_in_separate_dir_only(self):
        bad=self.put(self.game,self.a,b'X'*self.a['size']);p=self.plan(code='001_demo',local=self.game)
        self.assertEqual(p['missing'],3);self.assertEqual(d.execute(p,self.root,lambda _:None,lambda e,_:self.blobs[e['file']],local=self.game)['downloaded'],3);self.assertEqual(bad.read_bytes(),b'X'*self.a['size'])
        songs,_=build(self.game,self.index,None,self.base/'cache',extra_root=self.root);self.assertEqual(songs[0]['Audio'],str(d.dest_path(self.root,self.a)))
    def test_local_overlap_cli_and_scope_change(self):
        self.put(self.game,self.a);file=self.base/'index.json';file.write_text(json.dumps(self.index))
        cmd=[sys.executable,str(Path(d.__file__)), 'plan','--index',str(file),'--dest',str(self.root),'--local',str(self.game),'--categories','audio','--one']
        p=json.loads(subprocess.run(cmd,check=True,capture_output=True,text=True).stdout);self.assertEqual(p['local_existing'],1)
        changed=cmd.copy();changed[2]='download';changed[changed.index('audio')]='cover';changed+=['--expected',p['fingerprint']]
        self.assertNotEqual(subprocess.run(changed,capture_output=True).returncode,0);self.assertFalse(self.root.exists())
        overlap=cmd.copy();overlap[overlap.index('--dest')+1]=str(self.game/'nested');self.assertNotEqual(subprocess.run(overlap,capture_output=True).returncode,0)
if __name__=='__main__':unittest.main()
