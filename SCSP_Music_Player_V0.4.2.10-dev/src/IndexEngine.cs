using System.Diagnostics;
namespace SCSPMusicPlayer;
public static class IndexEngine {
    public static Task<string> Run(IEnumerable<string> args,CancellationToken ct,Action<string>? progress=null) => RunScript("music_index.py",args,ct,progress);
    public static Task<string> RunDownload(IEnumerable<string> args,CancellationToken ct,Action<string>? progress=null) => RunScript("target_download.py",args,ct,progress);
    public static Task<string> RunAudio(IEnumerable<string> args,CancellationToken ct) => RunScript("decode_bank.py",args,ct,progress:null);
    static async Task<string> RunScript(string scriptName,IEnumerable<string> args,CancellationToken ct,Action<string>? progress){
        var script=Path.Combine(AppContext.BaseDirectory,"engine",scriptName);
        if(!File.Exists(script))throw new FileNotFoundException("找不到 SCSP 资源引擎",script);
        var arguments=args.ToList();
        bool downloading=scriptName=="target_download.py"&&arguments.FirstOrDefault()=="download";
        string? cancelFile=downloading?Path.Combine(Path.GetTempPath(),"scsp-download-cancel-"+Guid.NewGuid().ToString("N")):null;
        if(cancelFile!=null)arguments.AddRange(new[]{"--cancel-file",cancelFile});
        if(arguments.FirstOrDefault()=="index"&&!arguments.Contains("--skip-covers"))arguments.Add("--skip-covers");
        var psi=new ProcessStartInfo("python"){UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true,StandardOutputEncoding=System.Text.Encoding.UTF8,StandardErrorEncoding=System.Text.Encoding.UTF8};
        psi.Environment["PYTHONUTF8"]="1";psi.ArgumentList.Add(script);foreach(var a in arguments)psi.ArgumentList.Add(a);
        Process proc;try{proc=Process.Start(psi)??throw new InvalidOperationException("无法启动 Python");}catch(System.ComponentModel.Win32Exception){throw new InvalidOperationException("找不到 Python。请安装或修复 Python 的 PATH 后重试。可先在 CMD 执行 python --version。");}
        using var p=proc;var error=new System.Text.StringBuilder();
        var stdout=p.StandardOutput.ReadToEndAsync();
        var stderr=Task.Run(async()=>{while(await p.StandardError.ReadLineAsync() is string line){if(error.Length<16000&&!line.StartsWith("DOWNLOAD ")&&!line.StartsWith("FILE "))error.AppendLine(line);progress?.Invoke(line);}});
        try{await p.WaitForExitAsync(ct);await stderr;var result=await stdout;if(p.ExitCode!=0)throw new InvalidDataException("SCSP 资源引擎失败：\n"+error);return result;}
        catch(OperationCanceledException){
            // Let the streaming engine remove its active .part file before forced termination.
            if(cancelFile!=null){try{File.WriteAllText(cancelFile,"cancel");await p.WaitForExitAsync().WaitAsync(TimeSpan.FromSeconds(25));}catch{}}
            try{if(!p.HasExited)p.Kill(true);}catch{}
            await p.WaitForExitAsync();await stderr;throw;
        }finally{if(cancelFile!=null)try{File.Delete(cancelFile);}catch{}}
    }
}
