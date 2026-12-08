import json, unittest
from test_target_download import TargetTests as Fixture
from test_decode_bank import DecodeTests as DecodeFixture
from music_extensions import validated_runway, historical_tracks, fingerprint
from music_index import build, prepare
import target_download as d
from decode_bank import decode

class ExtensionTests(unittest.TestCase):
    setUp=Fixture.setUp;add=Fixture.add;put=Fixture.put;plan=Fixture.plan
    def setup_mapping(self):
        self.r=self.add('001_demo_runway.acb',b'@UTFrunway','acb',64)
        self.theme=self.add('bgm_shinyrunway2025.acb',b'@UTFtheme','acb',64)
        self.theme_cover=self.add('music_jacket_shinyrunway.png',b'1234UnityFS\0theme','png',1)
        self.other=self.add('900_dresso.acb',b'@UTFother','acb',64)
        def row(id,sid,a,c):return dict(record_id=id,song_id=sid,audio_code=a['name'][:-4],title='Name '+str(sid),audio_resource=a['name'],audio_file=a['file'],audio_bytes=a['size'],cover_candidate=c['name'],cover_file=c['file'])
        self.mapping=dict(game_version='mock',resource_version='mock',records=[row(1,0,self.theme,self.theme_cover),row(2,1,self.r,self.c)])
    def test_mapping_and_theme_not_duplicated(self):
        self.setup_mapping()
        for e in (self.r,self.theme,self.theme_cover,self.c,self.other):self.put(self.root,e)
        songs,report=build(self.root,self.index,None,self.base/'cache',runway=self.mapping)
        self.assertEqual([(x['Category'],x['Id']) for x in songs],[('bgm','bgm_shinyrunway2025'),('runway','001_demo_runway')])
        self.assertEqual(report['counts']['runway_mapping_validated'],2)
        theme_detail=next(x for x in report['details'] if x['code']=='bgm_shinyrunway2025')
        self.assertEqual(theme_detail['cover_resource'],self.theme_cover['name'])
        self.assertEqual(theme_detail['cover_native'],self.theme_cover)
        self.assertEqual(theme_detail['cover'],'已定位封面，等待 C# 解码')
        p=self.plan(categories=['runway','bgm','cover'],runway=self.mapping)
        self.assertEqual(p['category_groups']['runway'],1);self.assertEqual(p['category_groups']['bgm'],1)
        self.assertIn(self.theme_cover['file'],{r['entry']['file'] for r in p['rows']})
        self.assertNotIn(self.other['file'],{r['entry']['file'] for r in p['rows']})
        self.assertEqual(self.plan(categories=['runway'],runway=self.mapping)['files'],1)
    def test_mismatch_fail_closed(self):
        self.setup_mapping();self.put(self.root,self.r);self.mapping['resource_version']='mock@other'
        with self.assertRaises(ValueError):self.plan(categories=['runway'],runway=self.mapping)
        songs,r=build(self.root,self.index,None,self.base/'cache',runway=self.mapping)
        self.assertFalse(songs);self.assertTrue(any('RUNWAY 映射已拒绝' in x for x in r['issues']))
    def test_bad_key_rejected(self):
        self.setup_mapping();self.mapping['records'][1]['audio_file']=self.a['file']
        with self.assertRaises(ValueError):validated_runway(self.index,self.mapping)
    def test_duplicate_mapping_rejected(self):
        self.setup_mapping();self.mapping['records'].append(dict(self.mapping['records'][1]))
        with self.assertRaises(ValueError):validated_runway(self.index,self.mapping)
    def test_no_mapping_no_runway_candidates(self):
        self.assertEqual(self.plan(categories=['runway'])['files'],0)
    def test_automatic_runway_and_theme(self):
        self.setup_mapping()
        for e in (self.r,self.theme,self.theme_cover,self.c,self.other):self.put(self.root,e)
        names=dict(game_version='mock',resource_version='mock',songs={'001_demo':dict(id=1,title='Official')})
        songs,r=build(self.root,self.index,names,self.base/'cache')
        self.assertEqual([(x['Category'],x['Id']) for x in songs],[('bgm','bgm_shinyrunway2025'),('runway','001_demo_runway')])
        self.assertEqual(songs[-1]['Title'],'Official');self.assertEqual(r['counts']['runway_auto_associated'],2)
        p=self.plan(categories=['runway','bgm','cover']);self.assertEqual(p['category_groups']['runway'],1)
        self.assertIn(self.theme_cover['file'],{r['entry']['file'] for r in p['rows']})
        self.assertEqual(self.plan(categories=['runway'])['files'],1)
    def test_automatic_runway_rejects_duplicate_or_missing_parent(self):
        self.setup_mapping();self.index['entries'].append(dict(self.r))
        p=self.plan(categories=['runway']);self.assertEqual(p['files'],0);self.assertTrue(p['issues'])
        self.index['entries'].pop();self.index['entries'].remove(self.a)
        p=self.plan(categories=['runway']);self.assertEqual(p['files'],0);self.assertTrue(p['issues'])
    def test_theme_without_runway_selection(self):
        self.setup_mapping();p=self.plan(categories=['bgm','cover'])
        self.assertIn(self.theme_cover['file'],{r['entry']['file'] for r in p['rows']})

    def test_explicit_banks_and_fallback_on_changed_identity(self):
        a=self.add('bgm_demo.acb',b'@UTFacb','acb',64);w=self.add('bgm_demo.awb',b'AFS2awb','awb',64)
        self.put(self.game,a);self.put(self.root,w)
        obs=dict(schema=1,game_version='mock',resource_version='old',banks=[dict(code='bgm_demo',entries=[fingerprint(a),fingerprint(w)],tracks=[dict(source=a['name'],subsong=1,name='same'),dict(source=w['name'],subsong=1,name='same'),dict(source=w['name'],subsong=2,name='')])])
        songs,r=build(self.game,self.index,None,self.base/'cache',extra_root=self.root,observations=obs)
        self.assertEqual([s['Id'] for s in songs],['bgm_demo__acb_0001','bgm_demo__awb_0001','bgm_demo__awb_0002']);self.assertTrue(all(s['ExactBank'] for s in songs))
        self.assertIsNone(songs[1]['Companion']);self.assertEqual(songs[2]['Subsong'],2)
        self.assertTrue(all(s['Cover'] is None for s in songs))
        self.assertTrue(all(x['cover']=='无封面候选' for x in r['details'] if x['code'] in {s['Id'] for s in songs}))
        req=self.base/'request.json';req.write_text(json.dumps(songs[1]));out=prepare(req,self.base/'prepared')
        self.assertEqual(out.suffix,'.awb');self.assertEqual(out.read_bytes(),self.blobs[w['file']]);self.assertFalse(out.with_suffix('.acb').exists())
        obs['banks'][0]['entries'][0]['checksum']+=1
        songs,r=build(self.game,self.index,None,self.base/'cache',extra_root=self.root,observations=obs)
        self.assertEqual(len(songs),1);self.assertNotIn('ExactBank',songs[0]);self.assertEqual(r['counts']['bgm_unexpanded_banks'],1)
class ExactDecodeTests(unittest.TestCase):
    setUp=DecodeFixture.setUp;fake=DecodeFixture.fake;result=DecodeFixture.result
    def test_explicit_acb_never_falls_back(self):
        with self.assertRaises(ValueError):decode(self.exe,self.acb,1,self.out,self.report,run=self.fake(fail=('.acb',)),allow_fallback=False,require_metadata=True)
        self.assertEqual(len(self.result()['attempts']),1);self.assertFalse(self.out.exists())
    def test_exact_out_of_range_no_decode(self):
        with self.assertRaises(ValueError):decode(self.exe,self.acb,3,self.out,self.report,run=self.fake(),allow_fallback=False,require_metadata=True)
        self.assertEqual(self.calls,[('-m','.acb')])
    def test_exact_metadata_failure_no_decode(self):
        with self.assertRaises(ValueError):decode(self.exe,self.acb,1,self.out,self.report,run=self.fake(probe_fail=('.acb',)),allow_fallback=False,require_metadata=True)
        self.assertEqual(self.calls,[('-m','.acb')])
    def test_exact_awb_second(self):
        decode(self.exe,self.awb,2,self.out,self.report,run=self.fake(),allow_fallback=False,require_metadata=True)
        self.assertEqual(self.result()['requested_subsong'],2);self.assertEqual(self.result()['selected'],self.awb.name)
del Fixture, DecodeFixture
