"""Updated source-level checks for the V0.4.1 download redesign (not a C# runtime test)."""
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Integration(unittest.TestCase):
    def test_modal_and_confirmation(self):
        m=(ROOT/'src/MainForm.cs').read_text();s=(ROOT/'src/DownloadForm.cs').read_text()
        for x in ['Button("定向下载…",OpenDownload)','form.ShowDialog(this)','if(!form.DownloadAttempted)return;', 'Button("独立资源目录…",ChooseExtra)']:
            self.assertIn(x,m)
        for x in ['i is 0 or 3','--expected','MessageBoxButtons.YesNo','IndexEngine.RunDownload','work?.Cancel()','args[0]="download"','plan.GetProperty("fingerprint")']:
            self.assertIn(x,s)
    def test_portable_no_python_install(self):
        s=(ROOT/'src/DownloadForm.cs').read_text();e=(ROOT/'src/IndexEngine.cs').read_text();p=(ROOT/'src/PlayerSettings.cs').read_text()
        self.assertIn('index.Text=local.Text=dest.Text=string.Empty',s)
        self.assertIn('RunScript("music_index.py"',e);self.assertIn('RunScript("target_download.py"',e)
        self.assertIn('DownloadRoot',p);self.assertIn('DownloadIndexPath',p)
        self.assertFalse((ROOT/'Install_Image_Dependencies.bat').exists())
    def test_merge_and_refresh(self):
        m=(ROOT/'src/MainForm.cs').read_text()
        self.assertIn('root.Text=string.Empty;',m)
        self.assertIn('if(extra.Length>0)args.AddRange(new[]{"--extra-root",extra});',m)
        self.assertIn('==DialogResult.Yes)await LoadIndex(downloadIndex)',m)
        self.assertNotIn('root.Text=form.Destination',m)
    def test_portable_build_and_runtime(self):
        for path in ['Build_and_Start.bat','Run_SelfTest.bat']:
            s=(ROOT/path).read_text();self.assertIn('setlocal',s);self.assertIn('PortableBuildEnv.bat',s)
        s=(ROOT/'tools/PortableBuildEnv.bat').read_text()
        for key in ['DOTNET_CLI_HOME','NUGET_PACKAGES','NUGET_HTTP_CACHE_PATH','NUGET_SCRATCH','TEMP','TMP','TMPDIR']:
            self.assertIn('set "'+key+'=',s)
        self.assertIn('EnvironmentVariableTarget.Process',(ROOT/'src/PortablePaths.cs').read_text())
        self.assertIn('PortablePaths.CleanupSession()', (ROOT/'src/Program.cs').read_text())
if __name__=='__main__':unittest.main()
