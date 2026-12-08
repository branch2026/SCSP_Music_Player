using System.Diagnostics;
using NAudio.Wave;
namespace SCSPMusicPlayer;
public sealed class Audio : IDisposable {
    WaveOutEvent? output; AudioFileReader? reader; string? sourcePath;
    bool pausedAfterSeek, endArmed, started, ended;
    sealed class Completion { public int Result; public Exception? Error; }
    Completion? completion;
    int Result => completion is { } signal ? System.Threading.Volatile.Read(ref signal.Result) : 0;
    public bool Ended => ended || (endArmed && State == PlaybackState.Stopped && Result == 1);
    public Exception? LastError { get; private set; }
    public TimeSpan Position => Ended ? Duration : (reader?.CurrentTime ?? TimeSpan.Zero);
    public TimeSpan Duration => reader?.TotalTime ?? TimeSpan.Zero;
    public bool Loaded => reader != null;
    public PlaybackState State => pausedAfterSeek ? PlaybackState.Paused : (output?.PlaybackState ?? PlaybackState.Stopped);
    public void Open(string path,float volume) {
        Close();try {
            reader=new AudioFileReader(path);output=new WaveOutEvent();
            var signal=new Completion();completion=signal;
            // Keep each completion separate so stale events cannot end a new output.
            output.PlaybackStopped+=(_,e)=>{
                signal.Error=e.Exception;
                System.Threading.Interlocked.Exchange(ref signal.Result,e.Exception==null?1:2);
            };
            output.Init(reader);output.Volume=volume;sourcePath=path;
        }catch{Close();throw;}
    }
    public void Play(){
        if(reader==null||output==null||sourcePath==null||State==PlaybackState.Playing)return;
        // Restart with a fresh output if a playback worker has stopped (even before its callback).
        if(Ended || (started && output.PlaybackState==PlaybackState.Stopped) || (reader.Length>0 && reader.Position>=reader.Length)){
            var path=sourcePath;var volume=output.Volume;Open(path,volume);
        }
        pausedAfterSeek=false;ended=false;LastError=null;
        if(completion is { } signal)System.Threading.Interlocked.Exchange(ref signal.Result,0);
        endArmed=true;started=true;
        try{output!.Play();}catch{Close();throw;}
    }
    public void Pause(){if(output?.PlaybackState==PlaybackState.Playing)output.Pause();}
    public void Stop(){
        // Internal reset only; do not reuse a stopped worker or consume it as natural EOF.
        if(sourcePath!=null&&output!=null){var path=sourcePath;var volume=output.Volume;Open(path,volume);}
    }
    // UI-thread consumer. Natural completion is determined by the stopped notification,
    // not by exact byte position (which can differ at the last decoded frame).
    public EndAction PollEnd(bool repeat){
        var action=PlaybackEndPolicy.Decide(endArmed,State==PlaybackState.Stopped,Result,repeat);
        if(action==EndAction.None)return action;
        endArmed=false;
        if(action==EndAction.Failed){LastError=completion?.Error;return action;}
        ended=true;
        if(action==EndAction.Repeat&&sourcePath!=null&&output!=null){
            var path=sourcePath;var volume=output.Volume;Open(path,volume);Play();
        }
        return action;
    }
    public void Seek(double fraction){
        if(reader==null||output==null||sourcePath==null)return;
        fraction=Math.Clamp(fraction,0,1);
        var previousState=State;var path=sourcePath;var volume=output.Volume;
        var target=TimeSpan.FromTicks((long)(Duration.Ticks*fraction));
        Open(path,volume);
        try{
            // Keep SCSP's manual-end contract: no automatic repeat, and paused stays paused.
            if(fraction>=1){ended=true;pausedAfterSeek=previousState==PlaybackState.Paused;return;}
            reader!.CurrentTime=target;
            if(reader.Length>0&&reader.Position>=reader.Length){ended=true;pausedAfterSeek=previousState==PlaybackState.Paused;return;}
            if(previousState==PlaybackState.Playing)Play();
            else pausedAfterSeek=previousState==PlaybackState.Paused;
        }catch{Close();throw;}
    }
    public void Volume(float value){if(output!=null)output.Volume=value;}
    public void Close(){endArmed=false;completion=null;output?.Dispose();output=null;reader?.Dispose();reader=null;sourcePath=null;pausedAfterSeek=false;started=false;ended=false;LastError=null;}
    public void Dispose()=>Close();
    public static async Task<string> Prepare(Song s,string decoder,string cache,CancellationToken ct){
        string ext=Path.GetExtension(s.Audio).ToLowerInvariant();
        if(s.Kind=="WAV"&&ext!=".wav"){Directory.CreateDirectory(cache);var dest=Path.Combine(cache,Guid.NewGuid()+".wav");File.Copy(s.Audio,dest);return dest;}
        if(ext is ".wav" or ".mp3" or ".m4a" or ".aac" or ".wma" or ".aiff" or ".aif")return s.Audio;
        if(!File.Exists(decoder))throw new InvalidOperationException("此格式需要 vgmstream-cli.exe。请通过‘解码器’选择官方工具；多音轨资源默认第 1 条，不保证是完整歌曲。");
        Directory.CreateDirectory(cache);var dir=Path.Combine(cache,Guid.NewGuid().ToString("N"));Directory.CreateDirectory(dir);var input=s.Audio;
        if(s.Native.HasValue){
            var request=Path.Combine(dir,"request.json");File.WriteAllText(request,System.Text.Json.JsonSerializer.Serialize(s,Library.Json));
            input=(await IndexEngine.Run(new[]{"prepare","--request",request,"--out",dir},ct)).Trim();
            if(!File.Exists(input))throw new InvalidDataException("资源引擎未生成音频文件");
        }else if(ext is not (".acb" or ".awb" or ".hca" or ".ogg" or ".flac")) {
            var suffix=s.Kind switch {"AWB / AFS2"=>".awb","CRI UTF（可能 ACB）"=>".acb","HCA"=>".hca","OGG（需转换）"=>".ogg","FLAC（需转换）"=>".flac",_=>throw new NotSupportedException(s.Kind)};
            input=Path.Combine(dir,"input"+suffix);File.Copy(s.Audio,input);
            if(suffix==".acb"&&File.Exists(Path.ChangeExtension(s.Audio,".awb")))File.Copy(Path.ChangeExtension(s.Audio,".awb"),Path.ChangeExtension(input,".awb"));
        }
        string wav=Path.Combine(dir,"decoded.wav");
        // CRI bank diagnostics and AWB fallback; ordinary audio formats retain the old path.
        if(Path.GetExtension(input).ToLowerInvariant() is ".acb" or ".awb"){
            var report=Path.Combine(PortablePaths.Root,"data","audio-diagnostics",Guid.NewGuid().ToString("N")+".json");
            var args=new List<string>{"--decoder",Path.GetFullPath(decoder),"--input",input,"--subsong",s.Subsong.ToString(System.Globalization.CultureInfo.InvariantCulture),"--out",wav,"--report",report};
            if(s.ExactBank)args.Add("--exact-bank");
            await IndexEngine.RunAudio(args,ct);
            if(!File.Exists(wav)||new FileInfo(wav).Length<=44)throw new InvalidDataException("解码失败：未生成有效 WAV");
            return wav;
        }
        var psi=new ProcessStartInfo(decoder){UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true};
        foreach(var arg in new[]{"-i","-s",s.Subsong.ToString(System.Globalization.CultureInfo.InvariantCulture),"-o",wav,input})psi.ArgumentList.Add(arg);
        using var p=Process.Start(psi)??throw new InvalidOperationException("无法启动解码器");var stdout=p.StandardOutput.ReadToEndAsync();var stderr=p.StandardError.ReadToEndAsync();
        try{await p.WaitForExitAsync(ct);}catch(OperationCanceledException){try{p.Kill(true);}catch{}throw;}
        var log=(await stdout)+"\n"+(await stderr);if(p.ExitCode!=0||!File.Exists(wav)||new FileInfo(wav).Length<=44)throw new InvalidDataException("解码失败："+log);return wav;
    }
    public static void Export(string input,string target){using var source=new AudioFileReader(input);WaveFileWriter.CreateWaveFile16(target,source);}
}
