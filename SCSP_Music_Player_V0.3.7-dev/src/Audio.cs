using System.Diagnostics;
using NAudio.Wave;
namespace SCSPMusicPlayer;
public sealed class Audio : IDisposable {
    WaveOutEvent? output; AudioFileReader? reader; string? sourcePath;
    bool pausedAfterSeek, repeatArmed;
    // Each output owns its own completion flag. A late notification from an
    // output disposed during seek/switch cannot affect the current output.
    sealed class Completion { public int Result; }
    Completion? completion;
    public TimeSpan Position => reader?.CurrentTime??TimeSpan.Zero;
    public TimeSpan Duration => reader?.TotalTime??TimeSpan.Zero;
    public bool Loaded=>reader!=null;
    public PlaybackState State=>pausedAfterSeek?PlaybackState.Paused:(output?.PlaybackState??PlaybackState.Stopped);
    public void Open(string path,float volume) {
        Close();try {
            reader=new AudioFileReader(path);output=new WaveOutEvent();
            var signal=new Completion();completion=signal;
            output.PlaybackStopped+=(_,e)=>System.Threading.Interlocked.Exchange(ref signal.Result,e.Exception==null?1:2);
            output.Init(reader);output.Volume=volume;sourcePath=path;
        }catch{Close();throw;}
    }
    public void Play(){
        if(reader==null||output==null)return;
        if(output.PlaybackState==PlaybackState.Playing)return;
        if(reader.Position>=reader.Length&&reader.Length>0){
            // A fresh output also protects manual replay after natural EOF.
            var path=sourcePath!;var volume=output.Volume;Open(path,volume);
        }
        pausedAfterSeek=false;
        if(completion!=null)System.Threading.Interlocked.Exchange(ref completion.Result,0);
        repeatArmed=false;output!.Play();repeatArmed=true;
    }
    public void Pause(){repeatArmed=false;output?.Pause();}
    public void Stop(){repeatArmed=false;output?.Stop();pausedAfterSeek=false;if(reader!=null)reader.Position=0;}
    // Called only by the UI timer, never directly by the audio worker.
    public bool TryRepeat(bool enabled){
        if(!repeatArmed||reader==null||output==null||completion==null||State!=PlaybackState.Stopped)return false;
        int result=System.Threading.Volatile.Read(ref completion.Result);
        if(result==0)return false; // Wait for the actual stopped notification.
        repeatArmed=false; // Consume this end even if looping is disabled.
        if(!enabled||result!=1||reader.Length<=0||reader.Position<reader.Length||sourcePath==null)return false;
        var path=sourcePath;var volume=output.Volume;
        Open(path,volume);Play();return true;
    }
    public void Seek(double fraction){
        if(reader==null||output==null||sourcePath==null)return;
        var previousState=State;
        var path=sourcePath;
        var volume=output.Volume;
        var target=TimeSpan.FromTicks((long)(Duration.Ticks*Math.Clamp(fraction,0,1)));
        // Never restart the stopped WaveOutEvent: its previous playback worker
        // may still be unwinding. Reopen the already prepared file on a fresh
        // reader/output pair, which also discards the old queued audio buffers.
        Open(path,volume);
        try{
            if(fraction>=1)reader!.Position=reader.Length;else reader!.CurrentTime=target;
            if(previousState==PlaybackState.Playing&&fraction<1&&reader.Position<reader.Length)Play();
            else pausedAfterSeek=previousState==PlaybackState.Paused;
        }catch{Close();throw;}
    }
    public void Volume(float value){if(output!=null)output.Volume=value;}
    public void Close(){repeatArmed=false;completion=null;output?.Dispose();output=null;reader?.Dispose();reader=null;sourcePath=null;pausedAfterSeek=false;}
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
        string wav=Path.Combine(dir,"decoded.wav");var psi=new ProcessStartInfo(decoder){UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true};
        foreach(var arg in new[]{"-i","-s",s.Subsong.ToString(System.Globalization.CultureInfo.InvariantCulture),"-o",wav,input})psi.ArgumentList.Add(arg);
        using var p=Process.Start(psi)??throw new InvalidOperationException("无法启动解码器");var stdout=p.StandardOutput.ReadToEndAsync();var stderr=p.StandardError.ReadToEndAsync();
        try{await p.WaitForExitAsync(ct);}catch(OperationCanceledException){try{p.Kill(true);}catch{}throw;}
        var log=(await stdout)+"\n"+(await stderr);if(p.ExitCode!=0||!File.Exists(wav)||new FileInfo(wav).Length<=44)throw new InvalidDataException("解码失败："+log);return wav;
    }
    public static void Export(string input,string target){using var source=new AudioFileReader(input);WaveFileWriter.CreateWaveFile16(target,source);}
}
