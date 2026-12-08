import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
import bgm_relation_research as r
import scsp_download as core

class RelationTests(unittest.TestCase):
    def test_exact_token_not_substring(self):
        d={'utakat':[{'code':'210_utakat','id':210}]}
        self.assertEqual(r.song_links(['bgm_Utakat_inst'],d)[0]['code'],'210_utakat')
        self.assertFalse(r.song_links(['bgm_utakatx','100','210'],d))
    def test_explicit_id_mismatch(self):
        d={'utakat':[{'code':'210_utakat','id':210}]}
        self.assertFalse(r.song_links(['211_Utakat_adv'],d))
        self.assertEqual(len(r.song_links(['210_Utakat_adv'],d)),1)
    def test_ambiguous_retained(self):
        d={'demo':[{'code':'001_demo','id':1},{'code':'002_demo','id':2}]}
        self.assertEqual(len(r.song_links(['bgm_demo'],d)),2)
        self.assertEqual(len(r.song_links(['001_demo'],d)),1)
    def test_chapter_pattern(self):
        self.assertEqual(r.scenario_join('bgm_adv_s01_01020000_06'),('s01_01020000','06'))
        self.assertEqual(r.scenario_join('bgm_s43_overlh'),(None,None))
    def test_literal_boundary_and_utf16(self):
        data=b'xxbgm_demo\0bgm_demo_suffix\0BGM_DEMO\0\0'+ 'bgm_demo'.encode('utf-16-le')+b'\0\0'
        hits=r.scan_decoded(data,{'bgm_demo','100'})
        self.assertEqual(sorted(h['encoding'] for h in hits),['ascii','utf-16-le'])
        self.assertTrue(all(h['status']=='literal_bytes_only' for h in hits))
    def test_confirm_required(self):
        with self.assertRaises(ValueError):r.acquire_samples({}, {},Path('uncreated'))
    def test_hash_and_version_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'i.json';p.write_text(json.dumps({'schema':1,'entries':[],'game_version':'g','resource_version':'r'}))
            z=Path(d)/'e.zip'
            with zipfile.ZipFile(z,'w') as f:
                for name,value in {'export-manifest.json':{'gameVersion':'g','resourceVersion':'r','index_sha256':'wrong'},'song-names.json':{},'master-tables.json':{},'localize-tables.json':{},'runway_mapping.json':{}}.items():f.writestr(name,json.dumps(value))
            with self.assertRaisesRegex(ValueError,'SHA-256'):r.load_inputs(p,z)
    def test_local_decode_and_no_overwrite(self):
        try:import lz4.frame
        except ImportError:self.skipTest('optional lz4 absent')
        data=lz4.frame.compress(b'\0bgm_demo\0')
        e={'id':'root/raw/s01_01020000_00.bytes','name':'s01_01020000_00.bytes','type':'bytes','catalog':'root/raw','resource_type':65,'size':len(data),'checksum':123,'seed':0,'label_crc':456};e['file']=core.real_name(e)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'D'/e['file'][:2]/e['file'];p.parent.mkdir(parents=True);p.write_bytes(data)
            report={'tracks':[{'bank':'bgm_demo','aliases':[]}],'priority_ids':[e['id']],'payload_candidates':[{'entry':r.fingerprint(e),'related_banks':['bgm_demo']}]}
            result=r.scan_local(report,{'entries':[e]},[root]);self.assertEqual(result['counts'],{'decoded':1});self.assertEqual(result['literal_hits'],1);self.assertEqual(p.read_bytes(),data)
            self.assertEqual(r.sample_state(root,e),'existing')
            p.write_bytes(b'x');self.assertEqual(r.sample_state(root,e),'conflict');self.assertEqual(r.scan_local(report,{'entries':[e]},[root])['counts'],{'error':1})
    def test_sample_header(self):
        e={'id':'root/raw/a.bytes','name':'a.bytes','type':'bytes','catalog':'root/raw','resource_type':65,'size':99,'checksum':1,'seed':0,'label_crc':2};e['file']=core.real_name(e)
        r.sample_header(e,b'\x04\x22\x4d\x18')
        with self.assertRaises(ValueError):r.sample_header(e,b'bad')
        e['resource_type']=64
        with self.assertRaises(ValueError):r.check_sample_entry(e)
