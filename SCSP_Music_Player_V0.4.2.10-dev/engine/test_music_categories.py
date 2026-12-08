"""Offline classification/merge/plan tests; fake headers are not audio validation."""
import unittest
from test_target_download import TargetTests
from music_index import build, prepare, bank_category
import target_download as d
import json

class CategoriesTests(unittest.TestCase):
    # Reuse fixture helpers without inheriting its test methods.
    setUp=TargetTests.setUp
    add=TargetTests.add
    put=TargetTests.put
    plan=TargetTests.plan
    download=TargetTests.download
    def extra(self):
        self.inst=self.add('001_demo_inst.acb',b'@UTFinst','acb',64)
        self.arr=self.add('001_demo_bgm.acb',b'@UTFarrangement','acb',64)
        self.bgm=self.add('bgm_home.acb',b'@UTFbank','acb',64)
        self.side=self.add('bgm_home.awb',b'AFS2bank','awb',64)
        self.event=self.add('inst_event_1.acb',b'@UTFevent','acb',64)
        self.voice=self.add('001_demo_01idol.acb',b'@UTFvoice','acb',64)
    def test_strict_taxonomy(self):
        self.extra()
        self.assertEqual([bank_category(e) for e in (self.a,self.inst,self.arr,self.bgm,self.side,self.event,self.voice)],['audio','instrumental','instrumental','bgm','bgm',None,None])
    def test_categories_dedup_and_legacy(self):
        self.extra()
        self.assertEqual(self.plan()['files'],5)
        self.assertEqual(self.plan(categories=['instrumental'])['files'],2)
        p=self.plan(categories=['bgm']);self.assertEqual((p['songs'],p['files']),(1,2))
        self.assertEqual(p['groups'][0]['code'],'bgm_home')
        p=self.plan(categories=['audio','instrumental','bgm','cover'])
        self.assertEqual((p['songs'],p['files']),(5,9))
        self.assertEqual(p['category_groups'],{'audio':2,'instrumental':2,'bgm':1})
        self.assertEqual(len({x['entry']['file'] for x in p['rows']}),9)
        self.assertEqual(self.plan(categories=['bgm'],one=True)['files'],2)
        self.assertEqual(self.plan(categories=['cover'])['files'],2)
    def test_split_pair_and_jacket_reuse(self):
        self.extra()
        for e in (self.a,self.b,self.inst,self.bgm,self.event,self.voice):
            self.put(self.game,e)
        for e in (self.c,self.arr,self.side):
            self.put(self.root,e)
        names=dict(game_version='mock',resource_version='mock',songs={'001_demo':{'id':1,'title':'テスト'}})
        songs,report=build(self.game,self.index,names,self.base/'cache',extra_root=self.root)
        self.assertEqual([s['Category'] for s in songs],['audio','instrumental','instrumental','bgm'])
        self.assertEqual([s['Title'] for s in songs],['テスト','テスト [BGM]','テスト [INST]','bgm_home'])
        self.assertEqual(report['counts']['cover_located'],3)
        self.assertEqual(report['counts']['catalog_main_codes'],2)
        bgm=songs[-1];self.assertEqual(bgm['Subsong'],1)
        self.assertIsNone(bgm['Cover'])
        detail=next(x for x in report['details'] if x['code']=='bgm_home')
        self.assertEqual(detail['cover'],'无封面候选')
        self.assertIsNone(detail['cover_native'])
        self.assertNotIn('bgm_generated_placeholders',report['counts'])
        self.assertEqual(bgm['CompanionAudio'],str(d.dest_path(self.root,self.side)))
        req=self.base/'req.json';req.write_text(json.dumps(bgm));path=prepare(req,self.base/'out')
        self.assertEqual(path.read_bytes(),self.blobs[self.bgm['file']])
        self.assertEqual(path.with_suffix('.awb').read_bytes(),self.blobs[self.side['file']])
        d.dest_path(self.root,self.side).unlink()
        songs,_=build(self.game,self.index,names,self.base/'cache',extra_root=self.root)
        self.assertFalse(any(s['Category']=='bgm' for s in songs))
    def test_download_bgm_then_skip(self):
        self.extra()
        p=self.plan(categories=['bgm'],one=True)
        self.assertEqual(self.download(p)['downloaded'],2)
        self.assertEqual(self.plan(categories=['bgm'])['existing'],2)
        songs,_=build(self.root,self.index,None,self.base/'cache')
        self.assertEqual(len(songs),1);self.assertEqual(songs[0]['Category'],'bgm')

# Avoid importing TestCase into unittest discovery under a public name.
del TargetTests
