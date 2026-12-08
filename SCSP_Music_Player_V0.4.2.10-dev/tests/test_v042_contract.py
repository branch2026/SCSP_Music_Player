import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class CategoryUi(unittest.TestCase):
    def test_download_controls(self):
        s=(R/'src/DownloadForm.cs').read_text()
        self.assertNotIn('指定歌曲代码',s)
        self.assertNotIn('code.Text',s)
        self.assertIn('{"audio","instrumental","bgm","cover","runway"}',s)
        self.assertNotIn('仅测试下载 1 组',s)
        self.assertNotIn('testOne',s)
        self.assertNotIn('"--one"',s)
        self.assertIn('RowCount=11',s)
        self.assertIn('Full(buttons,10)',s)
    def test_filter_native_cover(self):
        s=(R/'src/MainForm.cs').read_text()
        self.assertIn('category.SelectedIndexChanged+=(_,_)=>Filter()',s)
        self.assertIn('Library.Matches(s,q,Math.Max(0,category.SelectedIndex))',s)
        self.assertIn('NativeCovers.Apply',s)
        self.assertNotIn('PublicBgmCover.Apply',s)
        self.assertFalse((R/'src/PublicBgmCover.cs').exists())
    def test_default_and_legacy(self):
        self.assertIn('i is 0 or 3',(R/'src/DownloadForm.cs').read_text())
        self.assertIn('string? Category=null',(R/'src/Library.cs').read_text())
