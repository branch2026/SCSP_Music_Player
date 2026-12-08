"""Static integration checks; not a Windows UI test."""
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class LayoutAndDownload(unittest.TestCase):
    def test_transport_no_scroll_and_fit(self):
        s=(R/'src/MainForm.cs').read_text()
        self.assertIn('Dock=DockStyle.Fill,WrapContents=true,AutoScroll=false',s)
        self.assertNotIn('AutoScroll=true',s)
        self.assertIn('controls.GetPreferredSize(new Size(available,0)).Height',s)
        self.assertIn('bottom.Padding.Vertical+seek.Height+needed+4',s)
        self.assertIn('controls.Layout+=(_,_)=>FitBottom()',s)
        self.assertIn('bottom.SizeChanged+=(_,_)=>FitBottom()',s)
        self.assertIn('DpiChanged+=',s)
        self.assertIn('if(bottom.Height!=height)',s)
    def test_download_full_selected_categories(self):
        s=(R/'src/DownloadForm.cs').read_text()
        self.assertIn('new Control[]{preview,start,cancel,close}',s)
        self.assertNotIn('testOne',s)
        self.assertNotIn('"--one"',s)
        self.assertIn('foreach(int i in categories.CheckedIndices)a.Add(Keys[i])',s)
        self.assertIn('MessageBoxButtons.YesNo',s)
        self.assertIn('plan.GetProperty("fingerprint")',s)
        self.assertIn("a.add_argument('--one',action='store_true')",(R/'engine/target_download.py').read_text())
    def test_summary_real_newline(self):
        s=(R/'src/DownloadForm.cs').read_text()
        self.assertIn("string.Join(Environment.NewLine,lines)",s)
        self.assertIn('Replace("\\n",Environment.NewLine)',s)
