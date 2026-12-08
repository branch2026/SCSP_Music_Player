import json, struct, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import bgm_scenario_research as s
import bgm_relation_research as rel

CH='s01_08030000_00'

def chapter():
    return struct.pack('<5I',1,1,2,4,0)+s.fixed_encode(CH,28)+s.fixed_encode('CanvasEffect_Scanline',128)+s.fixed_encode('Se/se_adv/test',128)+s.fixed_encode('Bgm/bgm_demo/cue_demo',128)+b''.join(struct.pack('<5I',*v) for v in [(45,0,10001,0,0),(32,10001,0,0,0),(43,10001,0,0,10),(77,10001,0,0,0)])

def deps():
    return b'\x03'+struct.pack('<I',2)+b'\x04'+struct.pack('<4I',10,13,1,0)+b'\x04'+struct.pack('<5I',4,164,3,1,100600)+struct.pack('<I',2)+b''.join(struct.pack('<iI',-len(b)-1,len(b))+b for b in [b'bgm_demo',CH.encode()])+b'\0'*4

class ScenarioTests(unittest.TestCase):
    def test_chapter_roundtrip(self):
        d=chapter();o=s.parse_chapter(d,CH);self.assertEqual(s.encode_chapter(o),d);self.assertEqual(len(o['commands']),4);self.assertEqual(o['audio_paths'][1]['offset'],304)
    def test_reference_candidates(self):
        v=s.parse_chapter(chapter(),CH)['audio_paths'][1];self.assertEqual([r['opcode'] for r in v['reference_candidates']],[45,32,43]);self.assertEqual(v['bank'],'bgm_demo');self.assertEqual(v['cue'],'cue_demo')
    def test_chapter_truncated(self):
        with self.assertRaises(ValueError):s.parse_chapter(chapter()[:-1],CH)
    def test_chapter_wrong_identity(self):
        with self.assertRaises(ValueError):s.parse_chapter(chapter(),'s01_08030000_01')
    def test_chapter_unknown_header(self):
        with self.assertRaises(ValueError):s.parse_chapter(b'\x02'+chapter()[1:],CH)
    def test_nonzero_padding(self):
        d=bytearray(chapter());d[175]=1
        with self.assertRaises(ValueError):s.parse_chapter(d,CH)
    def test_deps_variable_records(self):
        d=deps();o=s.parse_deps(d,CH);self.assertEqual(s.encode_deps(o),d);self.assertEqual([r['extra_words'] for r in o['numeric_records']],[[],[100600]])
    def test_deps_invalid(self):
        with self.assertRaises(ValueError):s.parse_deps(deps()[:-1],CH)
        d=bytearray(deps());struct.pack_into('<I',d,18,0xffffffff)
        with self.assertRaises(ValueError):s.parse_deps(d,CH)
    def test_text_terminal_comma(self):
        d=json.dumps([{'key':'SCENARIO_'+CH+'_0000','text':'a,]'}]).encode();o=s.parse_text(d[:-1]+b',]',CH);self.assertEqual(o,dict(record_count=1,terminal_comma_removed_in_memory=True));self.assertFalse(s.parse_text(d,CH)['terminal_comma_removed_in_memory'])
    def test_text_bad_identity(self):
        with self.assertRaises(ValueError):s.parse_text(b'[{"key":"wrong","text":"a"}]',CH)
    def test_download_confirmation(self):
        with self.assertRaises(ValueError):s.acquire({}, {},Path('unused'),[],'all')
    def test_scopes(self):
        r=dict(priority_ids=['a'],payload_candidates=[dict(entry=dict(id='a')),dict(entry=dict(id='b'))]);self.assertEqual(len(s.select(r,'all')),2);self.assertEqual(len(s.select(r,'priority')),1)
    def test_real_fixture_summary(self):
        p=Path(__file__).resolve().parents[1]/'validation/bgm-scenario-20006600'
        r=json.loads((p/'scenario_analysis.json').read_text());m=json.loads((p/'bgm_mapping.json').read_text());self.assertEqual(r['summary']['chapter_commands'],630);self.assertEqual(r['summary']['counts']['deps_parsed'],2);self.assertEqual(len(m['records']),237);self.assertFalse(m['auto_apply']);self.assertTrue(all(not t['auto_apply'] for t in m['records']));self.assertEqual(r['bgm_path_links'][0]['track_candidates'][0]['subsong'],2)
