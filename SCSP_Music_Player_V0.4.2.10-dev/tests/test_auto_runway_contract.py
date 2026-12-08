"""Source-only contract: no manual mapping UI or implicit file load."""
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class AutoRunwayContract(unittest.TestCase):
    def test_no_mapping_dependency_in_normal_ui(self):
        for n in ('MainForm.cs','DownloadForm.cs','PlayerSettings.cs'):
            s=(R/'src'/n).read_text(encoding='utf8')
            for absent in ('ChooseRunway','FindRunway','RunwayPath','lastRunway','UsedRunway','ResolveRunway','runway_mapping.json','"--runway"'):
                self.assertNotIn(absent,s)
        self.assertIn('"SHINY RUNWAY"',(R/'src/MainForm.cs').read_text())
        self.assertIn('"runway"',(R/'src/DownloadForm.cs').read_text())
