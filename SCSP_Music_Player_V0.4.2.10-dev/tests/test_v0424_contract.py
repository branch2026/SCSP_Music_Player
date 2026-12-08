import hashlib, unittest, xml.etree.ElementTree as ET
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class Bundling(unittest.TestCase):
    def test_bundled_files(self):
        p=R/'tools/vgmstream';self.assertEqual(len(list(p.iterdir())),13);self.assertEqual(len(list(p.glob('*.dll'))),9);self.assertEqual((p/'vgmstream-cli.exe').read_bytes()[:2],b'MZ');self.assertTrue((p/'COPYING').is_file())
        e=ET.parse(R/'src/SCSPMusicPlayer.csproj');self.assertTrue(any('vgmstream' in n.get('Include','') and n.get('CopyToPublishDirectory')=='PreserveNewest' for n in e.iter('None')))
    def test_ui_and_engine(self):
        m=(R/'src/MainForm.cs').read_text();a=(R/'src/Audio.cs').read_text();e=(R/'src/IndexEngine.cs').read_text();d=(R/'src/DownloadForm.cs').read_text()
        for x in ['偶像演唱歌曲 / Music','伴奏 / Instrumental','歌曲名称表…','File.Exists(lastNames)?lastNames','if(!File.Exists(decoder)&&File.Exists(saved.Decoder))','tools","vgmstream","vgmstream-cli.exe']:
            self.assertIn(x,m)
        self.assertIn('偶像演唱歌曲（ACB / AWB）',d);self.assertNotIn('r2117',m);self.assertIn('IndexEngine.RunAudio',a);self.assertIn('"decode_bank.py"',e);self.assertIn('"audio-diagnostics"',a)
