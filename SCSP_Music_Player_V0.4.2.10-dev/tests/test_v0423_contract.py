"""Source-level integration checks, not Windows UI tests."""
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class ConcurrentUi(unittest.TestCase):
    def test_workers_and_categories(self):
        s=(R/'src/DownloadForm.cs').read_text();m=(R/'src/MainForm.cs').read_text()
        self.assertIn('workers.Items.AddRange(new object[]{1,2,4});workers.SelectedIndex=2',s)
        self.assertIn('inputs.Add(workers)',s);self.assertIn('"--workers"',s)
        self.assertIn('伴奏 / Instrumental',m);self.assertIn('伴奏音乐（Instrumental）',s)
    def test_summary_and_report(self):
        s=(R/'src/DownloadForm.cs').read_text()
        for x in ['category_files','string.Join(Environment.NewLine,lines)','ConcurrentQueue<JsonElement>','StartsWith("FILE ")','observedFiles=fileEvents.ToArray()','stem+".json"']:
            self.assertIn(x,s)
        self.assertNotIn('"[待下载]',s)
    def test_bound_and_transport(self):
        s=(R/'engine/target_download.py').read_text();t=(R/'engine/download_transport.py').read_text()
        for x in ['ThreadPoolExecutor(max_workers=count','workers=args.workers','TaskControl','control.stop.set()','workers not in (1,2,4)']:
            self.assertIn(x,s)
        for x in ['http.client.HTTPSConnection','getproxies()','ProxyTransport','NoRedirect']:
            self.assertIn(x,t)
