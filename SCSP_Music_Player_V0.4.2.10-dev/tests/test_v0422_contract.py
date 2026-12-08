"""Static checks, not C# runtime verification."""
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class DownloadUi(unittest.TestCase):
    def test_progress_and_names(self):
        s=(R/'src/DownloadForm.cs').read_text()
        for x in ['DOWNLOAD ','实时速度：','平均速度：','已用：','剩余：','下载进度','伴奏音乐','[','GetProperty("total")']:
            self.assertIn(x,s)
        self.assertNotIn('伴奏候选',s)
        self.assertNotIn('校验进度',s)
        self.assertNotIn('伴奏候选',(R/'src/MainForm.cs').read_text())
    def test_cooperative_cancel(self):
        s=(R/'src/IndexEngine.cs').read_text()
        for x in ['--cancel-file','Path.GetTempPath()','File.WriteAllText(cancelFile','WaitAsync(TimeSpan.FromSeconds(25))','File.Delete(cancelFile)']:
            self.assertIn(x,s)
