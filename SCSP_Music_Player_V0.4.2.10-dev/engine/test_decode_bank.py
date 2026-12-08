import tempfile, unittest, json, wave
from pathlib import Path
from types import SimpleNamespace
from decode_bank import decode, metadata
from test_target_download import TargetTests as Fixture
from music_index import build

class DecodeTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.base=Path(t.name)
        self.acb=self.base/'bgm_adv.acb';self.acb.write_bytes(b'@UTFmock')
        self.awb=self.acb.with_suffix('.awb');self.awb.write_bytes(b'AFS2mock')
        self.exe=self.base/'vgmstream-cli.exe';self.exe.touch()
        self.out=self.base/'decoded.wav';self.report=self.base/'diagnostic.json';self.calls=[]
    def fake(self, fail=(), bad=(), probe_fail=()):
        def run(exe,args):
            bank=Path(args[-1]);self.calls.append((args[0],bank.suffix))
            if args[0]=='-m':
                return SimpleNamespace(returncode=int(bank.suffix in probe_fail),stdout=json.dumps({'streamInfo':{'total':8 if bank.suffix=='.awb' else 2,'name':'demo'},'sampleRate':48000,'numberOfSamples':16}),stderr='no subsongs' if bank.suffix in probe_fail else '')
            target=Path(args[args.index('-o')+1]);
            if bank.suffix in bad or bank.suffix in fail: target.write_bytes(b'invalid')
            else:
                with wave.open(str(target),'wb') as w: w.setparams((1,2,48000,0,'NONE','not compressed'));w.writeframes(b'\x01\x00'*16)
            return SimpleNamespace(returncode=int(bank.suffix in fail),stdout='',stderr='bank has no subsongs' if bank.suffix in fail else '')
        return run
    def perform(self,**kw):return decode(self.exe,self.acb,1,self.out,self.report,run=self.fake(**kw))
    def result(self):return json.loads(self.report.read_text())
    def test_acb_success_no_awb(self):
        self.assertEqual(self.perform(),self.out);self.assertEqual(self.calls,[('-m','.acb'),('-i','.acb')]);self.assertEqual(self.result()['track_count'],2);self.assertFalse(self.result()['fallback'])
    def test_acb_failure_awb_success(self):
        self.perform(fail=('.acb',),probe_fail=('.acb',));r=self.result();self.assertTrue(r['fallback']);self.assertEqual(r['track_count'],8);self.assertEqual(r['selected'],self.awb.name);self.assertFalse(self.out.with_suffix('.part.wav').exists())
    def test_invalid_wave_fallback(self):self.perform(bad=('.acb',));self.assertTrue(self.result()['fallback'])
    def test_probe_failure_keeps_working_acb(self):self.perform(probe_fail=('.acb',));self.assertIsNone(self.result()['track_count']);self.assertFalse(self.result()['fallback'])
    def test_both_fail(self):
        with self.assertRaises(ValueError):self.perform(fail=('.acb','.awb'))
        self.assertFalse(self.out.exists());self.assertFalse(self.out.with_suffix('.part.wav').exists());self.assertEqual(self.result()['result'],'failed');self.assertEqual(len(self.result()['attempts']),2)
    def test_no_sidecar(self):
        self.awb.unlink()
        with self.assertRaises(ValueError):self.perform(fail=('.acb',))
        self.assertEqual(len(self.result()['attempts']),1)
    def test_no_remap_nondefault_track(self):
        with self.assertRaises(ValueError):decode(self.exe,self.acb,2,self.out,self.report,run=self.fake(fail=('.acb',)))
        self.assertEqual(len(self.result()['attempts']),1)
    def test_awb_direct(self):
        decode(self.exe,self.awb,1,self.out,self.report,run=self.fake());self.assertEqual(self.result()['track_count'],8)
    def test_existing_output_protected(self):
        self.out.write_bytes(b'keep')
        with self.assertRaises(ValueError):self.perform()
        self.assertEqual(self.out.read_bytes(),b'keep')
    def test_metadata_count_bound(self):
        with self.assertRaises(ValueError):metadata(SimpleNamespace(returncode=0,stdout='{"streamInfo":{"total":10001}}'))

class NameTests(unittest.TestCase):
    setUp=Fixture.setUp;add=Fixture.add;put=Fixture.put
    def test_cross_resource_and_bad_id(self):
        for e in (self.a,self.b,self.a2,self.c,self.c2):self.put(self.root,e)
        n=dict(game_version='mock',resource_version='previous',songs={'001_demo':{'id':1,'title':'正式曲名'},'002_other':{'id':3,'title':'错误'}})
        songs,r=build(self.root,self.index,n,self.base/'cache');self.assertEqual([s['Title'] for s in songs],['正式曲名','002_other']);self.assertEqual(r['counts']['localized_audio'],1);self.assertEqual(r['counts']['name_unmatched_audio'],1);self.assertIn('资源版本不同',r['issues'][0]);self.assertEqual(r['names_version']['resource_version'],'previous')
        n['game_version']='other';songs,r=build(self.root,self.index,n,self.base/'cache');self.assertEqual(songs[0]['Title'],'001_demo')
    def test_malformed_table(self):
        self.put(self.root,self.a2);songs,r=build(self.root,self.index,[],self.base/'cache');self.assertEqual(songs[0]['Title'],'002_other');self.assertTrue(r['issues'])

del Fixture
