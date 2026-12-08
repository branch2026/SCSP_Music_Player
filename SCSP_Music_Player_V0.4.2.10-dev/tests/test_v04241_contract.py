"""Targeted source regression checks for CS7036; not a C# compiler."""
import re
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
R = Path(__file__).resolve().parents[1]

class BuildFix(unittest.TestCase):
    def test_all_runscript_wrappers_supply_required_progress(self):
        s = (R/'src/IndexEngine.cs').read_text(encoding='utf-8')
        self.assertRegex(s, r'RunScript\(string scriptName,IEnumerable<string> args,CancellationToken ct,Action<string>\? progress\)')
        calls = re.findall(r'=>\s*RunScript\(([^;]+)\);', s)
        self.assertEqual(calls, ['"music_index.py",args,ct,progress', '"target_download.py",args,ct,progress', '"decode_bank.py",args,ct,progress:null'])

    def test_hotfix_version(self):
        e = ET.parse(R/'src/SCSPMusicPlayer.csproj')
        self.assertEqual(e.find('.//InformationalVersion').text, '0.4.2.10-dev')
        self.assertIn('V0.4.2.10-dev', (R/'src/MainForm.cs').read_text(encoding='utf-8'))
