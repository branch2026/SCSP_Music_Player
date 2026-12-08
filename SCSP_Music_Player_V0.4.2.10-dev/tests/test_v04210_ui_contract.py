"""Source-level toolbar regression checks; not a Windows UI runtime test."""
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1]
MAIN = (R / 'src/MainForm.cs').read_text(encoding='utf-8')
TOOLBAR = MAIN.split('var top=new FlowLayoutPanel', 1)[1].split('var filter=', 1)[0]

class ToolbarContract(unittest.TestCase):
    def test_legacy_buttons_removed_methods_retained(self):
        for label, method in [('导入歌曲清单', 'ImportManifest'), ('保存歌曲清单', 'SaveManifest'), ('索引报告', 'SaveReport')]:
            self.assertNotIn(f'Button("{label}"', MAIN)
            self.assertIn(f'void {method}()', MAIN)
        self.assertNotIn('可保存索引报告', MAIN)
        self.assertIn('Library.LoadManifest(d.FileName)', MAIN)
        self.assertIn('JsonSerializer.Serialize(songs,Library.Json)', MAIN)
        self.assertIn('File.Copy(indexReport,indexDialog.FileName,true)', MAIN)

    def test_decoder_only_if_bundled_executable_missing_at_startup(self):
        default = 'decoder=Path.Combine(AppContext.BaseDirectory,"tools","vgmstream","vgmstream-cli.exe");'
        check = 'bool bundledDecoderAvailable=File.Exists(decoder);'
        fallback = 'if(!File.Exists(decoder)&&File.Exists(saved.Decoder))decoder=saved.Decoder;'
        self.assertLess(MAIN.index(default), MAIN.index(check))
        self.assertLess(MAIN.index(check), MAIN.index(fallback))
        self.assertIn('if(!bundledDecoderAvailable)top.Controls.Add(Button("解码器…",ChooseDecoder));', TOOLBAR)
        self.assertEqual(MAIN.count('Button("解码器…",ChooseDecoder)'), 1)
        self.assertIn('void ChooseDecoder()', MAIN)
        self.assertIn('Audio.Prepare(s,decoder,cache,lifetime.Token)', MAIN)
        self.assertIn('Decoder=decoder', MAIN)

    def test_internal_report_manifest_and_cover_flow_remain(self):
        for fragment in ['Path.Combine(output,"scsp_music_library.json")', 'Path.Combine(output,"SCSP_index_report.json")', '"--output",manifest,"--report",rep', 'Library.LoadManifest(manifest)', 'NativeCovers.Apply(list,rep,', 'indexReport=rep', 'JsonDocument.Parse(File.ReadAllText(rep))']:
            self.assertIn(fragment, MAIN)

    def test_primary_controls_remain(self):
        for fragment in ['root,Button("浏览…",ChooseRoot)', 'Button("导入资源索引",ImportIndex)', 'cancelScan,scanBar,extractCovers', 'Button("歌曲名称表…",ChooseNames)', 'Button("定向下载…",OpenDownload)', 'Button("独立资源目录…",ChooseExtra)']:
            self.assertIn(fragment, TOOLBAR)
        for fragment in ['Button("播放 / 继续",Play)', 'Button("暂停",Pause)', 'Button("导出 WAV",ExportOne)', 'Button("批量导出",ExportAll)', 'grid.SongClicked+=HandleSongClick']:
            self.assertIn(fragment, MAIN)

if __name__ == '__main__': unittest.main()
