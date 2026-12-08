namespace SCSPMusicPlayer;
internal static class Program
{
    [STAThread] static void Main(string[] args) {
        ApplicationConfiguration.Initialize();
        try {
            try { PortablePaths.Initialize(); }
            catch(Exception ex) {
                MessageBox.Show("无法在软件目录中创建或写入配置/缓存。请将软件移至有写入权限的目录后重试。\n\n"+PortablePaths.Root+"\n"+ex.Message,
                    "SCSP Music Player",MessageBoxButtons.OK,MessageBoxIcon.Error);
                return;
            }
            if(args.Length==4 && args[0]=="--research-image") {
                try { NativeCovers.ExtractResearchImage(args[1],args[2],args[3]); }
                catch(Exception ex) { Console.Error.WriteLine(ex.Message); Environment.ExitCode=1; }
                return;
            }
            Application.Run(new MainForm());
        } finally { PortablePaths.CleanupSession(); }
    }
}
