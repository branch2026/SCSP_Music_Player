import struct,unittest
from bgm_public_cover_research import unityfs,inspect_bundle,visual,UI
from bgm_scenario_research import parse_text,parse_deps,encode_deps
from test_bgm_scenario_research import deps,CH

def bundle(payload=b'jacketIcon\0RunwayBgmCell\0'):
    info=b'\0'*16+struct.pack('>I IIH I QQI',1,len(payload),len(payload),0,1,0,len(payload),0)+b'CAB-test\0'
    prefix=b'UnityFS\0'+struct.pack('>I',8)+b'5.x.x\0'+b'6000.1.16f1\0'
    length=(len(prefix)+20+15)&~15;total=length+len(info)+len(payload)
    return (prefix+struct.pack('>QIII',total,len(info),len(info),0x40)).ljust(length,b'\0')+info+payload
class PublicTests(unittest.TestCase):
    def test_bundle_nodes(self):
        d=bundle();m,n=unityfs(d);self.assertEqual(n[0][1],b'jacketIcon\0RunwayBgmCell\0');self.assertEqual(m['blocks'],1)
    def test_strings(self):
        r=inspect_bundle(bundle());self.assertEqual([v['text'] for v in r['nodes'][0]['string_clues']],['jacketIcon','RunwayBgmCell'])
    def test_truncated(self):
        with self.assertRaises(ValueError):unityfs(bundle()[:-1])
    def test_nonbundle(self):
        with self.assertRaises(ValueError):unityfs(b'x'*100)
    def test_name_filters(self):
        self.assertFalse(visual('music_jacket_1.png'));self.assertFalse(visual('tx_bgmodel_3000.png'));self.assertTrue(visual('music_jacket_shinyrunway.png'));self.assertTrue(UI.search('runwaybgmsettingpopupview.prefab'));self.assertFalse(UI.search('bgmodel_123.prefab'))
    def test_deps_identity_first(self):
        d=deps();o=parse_deps(d,CH);o['strings'].reverse();v=encode_deps(o);self.assertEqual(encode_deps(parse_deps(v,CH)),v)
    def test_deps_identity_duplicate(self):
        o=parse_deps(deps(),CH);o['strings'].append(o['strings'][-1]);
        with self.assertRaises(ValueError):parse_deps(encode_deps(o),CH)
    def test_cross_and_bracket(self):
        import json
        rows=[dict(key='SCENARIO_'+CH+'_0001',text='a'),dict(key='SCENARIO_s01_05030000_06_0016',text='b'),dict(key='SCENARIO_['+CH+'_0251]',text='c')];o=parse_text(json.dumps(rows).encode(),CH);self.assertEqual(o['record_count'],3);self.assertEqual(len(o['cross_chapter_keys']),1);self.assertEqual(len(o['bracket_keys']),1)
    def test_foreign_only_rejected(self):
        with self.assertRaises(ValueError):parse_text(b'[{"key":"SCENARIO_s01_05030000_06_0016","text":"a"}]',CH)
