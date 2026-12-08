"""Source-level integration checks, NOT a Windows UI or C# runtime test."""
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return (ROOT / name).read_text(encoding="utf-8")

class ContractTests(unittest.TestCase):
    def test_portable_settings(self):
        s = read("src/PlayerSettings.cs")
        self.assertIn("PortablePaths.SettingsFile", s)
        self.assertIn('Path.Combine(root,"config","settings.json")',read("src/PortablePaths.cs"))
        self.assertNotIn('SpecialFolder.LocalApplicationData', s)
        self.assertIn('File.Move(temporary, path, true)', s)
        self.assertIn('Math.Clamp(value.Volume, 0, 100)', s)
        self.assertIn('if (File.Exists(temporary)) File.Delete(temporary)', s)
        m = read('src/MainForm.cs')
        self.assertIn('timer.Stop();SaveSettings();audio.Dispose();', m)
        self.assertIn('repeat.Checked=saved.Repeat;extractCovers.Checked=saved.ExtractCovers;', m)

    def test_index_selection(self):
        m = read('src/MainForm.cs')
        self.assertIn('if(File.Exists(lastIndex)){d.InitialDirectory=Path.GetDirectoryName(lastIndex)!;', m)
        self.assertIn('File.Exists(lastNames)?lastNames:Path.Combine(folder,"song-names.json")', m)
        self.assertIn('Path.Combine(AppContext.BaseDirectory,"tools","vgmstream","vgmstream-cli.exe")', m)
        self.assertIn('songs=list;indexReport=rep;lastIndex=index;', m)
        self.assertNotIn('LoadIndex(', m.split('void SaveSettings()')[0]) # No startup auto-import; explicit names selection may refresh.

    def test_demo_is_test_only(self):
        self.assertFalse((ROOT/'Demo').exists())
        self.assertEqual(len(list((ROOT/'tests/fixtures/Demo').iterdir())), 7)
        self.assertNotIn('Button("演示"',read('src/MainForm.cs'))
        self.assertNotIn('void Demo()',read('src/MainForm.cs'))
        self.assertNotIn('Demo',read('src/SCSPMusicPlayer.csproj'))
        self.assertIn('tests\\fixtures\\Demo',read('Run_SelfTest.bat'))

    def test_end_state_and_manual_seek(self):
        a=read('src/Audio.cs'); policy=read('src/PlaybackEndPolicy.cs')
        self.assertIn('signal.Error=e.Exception;',a)
        self.assertIn('endArmed=false;completion=null;',a)
        self.assertIn('if(fraction>=1){ended=true;pausedAfterSeek=previousState==PlaybackState.Paused;return;}',a)
        self.assertIn('started && output.PlaybackState==PlaybackState.Stopped',a)
        self.assertIn('2 => EndAction.Failed',policy)
        self.assertIn('if (!armed || !stopped) return EndAction.None;',policy)
        self.assertNotIn('TryRepeat(',a)
        self.assertIn('bool wasPlaying=audio.State==PlaybackState.Playing;',read('src/MainForm.cs'))

    def test_build_no_new_dependencies(self):
        m=read('src/MainForm.cs')
        self.assertIn('AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,Padding=new Padding(8),WrapContents=true,AutoScroll=false',m)
        project=ET.parse(ROOT/'src/SCSPMusicPlayer.csproj')
        refs={x.attrib['Include']:x.attrib['Version'] for x in project.iter('PackageReference')}
        self.assertEqual(refs,{'NAudio':'2.2.1','AssetsTools.NET':'3.0.5','AssetsTools.NET.Texture':'3.0.2'})
        self.assertEqual(project.find('.//Version').text,'0.4.2.10')
        self.assertFalse((ROOT/'.venv').exists())

if __name__=='__main__': unittest.main()
