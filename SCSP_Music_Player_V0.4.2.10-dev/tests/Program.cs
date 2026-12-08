using SCSPMusicPlayer;
using System.Text.Json;
var demo=args.Length>0?Path.GetFullPath(args[0]):throw new ArgumentException("Demo folder required");
void Check(bool condition,string title){if(!condition)throw new Exception("FAIL: "+title);Console.WriteLine("PASS: "+title);}
var r=Library.Scan(demo,CancellationToken.None);
Check(r.Songs.Count==3,"3 manifest songs, no duplicates");
Check(r.Songs.All(s=>s.Evidence=="清单指定"&&File.Exists(s.Audio)&&File.Exists(s.Cover)),"manifest and jackets");
Check(r.Scan.Hits.Count(h=>h.Kind=="WAV")==3,"WAV signatures");
Check(r.Images==3,"image signatures");
Check(Library.Key("jacket_demo_01.png")==Library.Key("music_demo_01.wav"),"exact normalized match");
var tmp=Path.Combine(Path.GetTempPath(),Guid.NewGuid().ToString("N"));Directory.CreateDirectory(tmp);
try {File.Copy(r.Songs[0].Audio,Path.Combine(tmp,"music_test.wav"));File.Copy(r.Songs[0].Cover!,Path.Combine(tmp,"jacket_test.png"));File.WriteAllBytes(Path.Combine(tmp,"unknown_bank"),"AFS2"u8.ToArray());var t=Library.Scan(tmp,CancellationToken.None);Check(t.Songs.Count==2,"native signature candidate");Check(t.Songs.Any(s=>s.Id=="test"&&s.Cover!=null),"cover association");Check(t.Songs.Any(s=>s.Kind=="AWB / AFS2"&&s.Evidence=="未分类音频"),"unclassified bank not confirmed song");}finally{Directory.Delete(tmp,true);}

var limited=Library.Scan(demo,CancellationToken.None,null,2);
Check(limited.Scan.Files==2&&limited.Scan.IsPartial,"bounded quick diagnostic");
using(var cancelled=new CancellationTokenSource()){cancelled.Cancel();try{Library.Scan(demo,cancelled.Token);throw new Exception("FAIL: cancellation");}catch(OperationCanceledException){Console.WriteLine("PASS: cancellation");}}

// Scroll geometry: no Windows UI dependency.
var g=SongGridLayout.Create(1080,425,192);
Check(g.Columns==6&&g.Rows==32&&g.MaxOffset>0,"192-song grid geometry");
Check(g.Visible(0,0,425).First==0,"top row visible");
Check(g.Visible(g.MaxOffset,0,425).End==192,"last song reachable");
Check(g.Hit(13,13,0)==0&&g.Hit(185,13,0)==1&&g.Hit(10,13,0)==-1,"click hit and gap");
Check(g.Hit(13,13,193)==6,"scrolled hit test");
Check(g.OffsetFor(191,0)==g.MaxOffset-13,"reveal final tile");
var small=SongGridLayout.Create(820,425,192);
Check(small.Columns==4&&small.Visible(small.MaxOffset,0,425).End==192,"resize and last row");
Check(SongGridLayout.Create(1000,425,0).MaxOffset==0,"empty grid");

// Smooth wheel math: these run without Windows UI dependencies.
Check(SmoothScroll.WheelDistance(120,3,800)==144,"normal wheel distance");
Check(SmoothScroll.WheelDistance(30,3,800)==36,"high-resolution wheel fraction");
Check(SmoothScroll.WheelDistance(-120,-1,800)==-800,"page wheel setting");
Check(SmoothScroll.WheelDistance(120,0,800)==0,"disabled wheel setting");
Check(SmoothScroll.WheelTarget(500,700,144,1000)==356,"immediate reversal");
Check(SmoothScroll.WheelTarget(100,200,-144,1000)==344,"accumulate same direction");
Check(SmoothScroll.WheelTarget(0,0,144,1000)==0&&SmoothScroll.WheelTarget(900,950,-144,1000)==1000,"clamped wheel target");
foreach(var (start,end) in new[]{(0.0,144.0),(500.0,0.0),(10.0,10000.0)}) {
    double pos=start;
    for(int i=0;i<120;i++) {double next=SmoothScroll.Advance(pos,end,15);if(next<Math.Min(pos,end)||next>Math.Max(pos,end))throw new Exception("FAIL: smooth overshoot");pos=next;}
    Check(pos==end,"smooth scroll settles without overshoot");
}

// Portable settings tests with an isolated scratch folder; no writes to real player settings.
var settingsDir=Path.Combine(Path.GetTempPath(),Guid.NewGuid().ToString("N"));
var settingsFile=Path.Combine(settingsDir,"config","settings.json");
try {
    var defaults=PlayerSettings.Load(settingsFile,out var warning);
    Check(defaults.Volume==70&&!defaults.Repeat&&defaults.ExtractCovers&&defaults.ResourceRoot==null&&warning==null,"settings defaults");
    new PlayerSettings{ResourceRoot="G:/游戏",IndexPath="G:/索引/index.json",NamesPath="G:/索引/names.json",Decoder="G:/tools/vgmstream-cli.exe",Volume=41,Repeat=true,ExtractCovers=false}.Save(settingsFile);
    var loaded=PlayerSettings.Load(settingsFile,out warning);
    Check(loaded.ResourceRoot=="G:/游戏"&&loaded.IndexPath=="G:/索引/index.json"&&loaded.NamesPath=="G:/索引/names.json"&&loaded.Decoder=="G:/tools/vgmstream-cli.exe"&&loaded.Volume==41&&loaded.Repeat&&!loaded.ExtractCovers&&warning==null,"settings round trip");
    loaded.Volume=120;loaded.Save(settingsFile);
    Check(PlayerSettings.Load(settingsFile,out warning).Volume==100,"settings clamp and replace");
    Check(Directory.GetFiles(Path.GetDirectoryName(settingsFile)!).Length==1,"settings no temp residue");
    File.WriteAllText(settingsFile,"{invalid");
    Check(PlayerSettings.Load(settingsFile,out warning).Volume==70&&warning!=null,"corrupt settings fallback");
}finally{if(Directory.Exists(settingsDir))Directory.Delete(settingsDir,true);}
Check(PlaybackEndPolicy.Decide(true,true,1,false)==EndAction.Finished,"natural end");
Check(PlaybackEndPolicy.Decide(true,true,1,true)==EndAction.Repeat,"natural repeat");
Check(PlaybackEndPolicy.Decide(true,true,2,true)==EndAction.Failed,"playback error never repeats");
Check(PlaybackEndPolicy.Decide(true,true,0,true)==EndAction.None,"await current completion");
Check(PlaybackEndPolicy.Decide(false,true,1,true)==EndAction.None,"manual stop or seek end disarmed");
Check(PlaybackEndPolicy.Decide(true,false,1,true)==EndAction.None,"still playing or paused");

// Category contract: old manifests remain readable, indexed category is explicit.
var sample=r.Songs[0];
Check(Library.MusicCategory(sample with{Id="001_demo",Category="audio"})==1,"song category");
Check(Library.MusicCategory(sample with{Id="001_demo_inst",Category="instrumental"})==2,"instrumental category");
Check(Library.MusicCategory(sample with{Id="bgm_home",Category="bgm"})==3,"bgm category");
Check(Library.MusicCategory(sample with{Id="001_demo_bgm",Category=null})==2,"legacy arrangement id");
Check(Library.MusicCategory(sample with{Id="inst_event_1",Category=null})==0,"event is not verified instrumental");
Check(Library.Matches(sample with{Id="bgm_home",Category="bgm"},"home",3),"combined search and category");
Check(!Library.Matches(sample with{Id="bgm_home",Category="bgm"},"home",1),"exclude wrong category");

// V0.4.2.9-dev: imported old BGM manifests must not resurrect generated category art.
var coverTmp=Path.Combine(Path.GetTempPath(),Guid.NewGuid().ToString("N"));Directory.CreateDirectory(coverTmp);
try {
    var oldCover=Path.Combine(coverTmp,"scsp_bgm_placeholder_v2_home.png");
    var nativeCover=Path.Combine(coverTmp,"music_jacket_shinyrunway.png");
    File.Copy(sample.Cover!,oldCover);File.Copy(sample.Cover!,nativeCover);
    var oldBgm=sample with{Id="bgm_home__awb_0002",Category="bgm",Subsong=2,ExactBank=true,Cover=oldCover};
    var nativeBgm=sample with{Id="bgm_shinyrunway2025",Category="bgm",Cover=nativeCover};
    var noCover=sample with{Id="bgm_live",Category="bgm",Cover=null};
    var manifestPath=Path.Combine(coverTmp,"scsp_music_manifest.json");
    File.WriteAllText(manifestPath,JsonSerializer.Serialize(new[]{oldBgm,nativeBgm,noCover,sample},Library.Json));
    var restored=Library.LoadManifest(manifestPath);
    Check(restored[0].Cover==null&&restored[0].Subsong==2&&restored[0].ExactBank&&restored[0].Audio==oldBgm.Audio,"legacy BGM art ignored, audio and track retained");
    Check(restored[1].Cover==nativeCover&&restored[2].Cover==null&&restored[3].Cover==sample.Cover,"native and existing covers retained");
    Check(File.Exists(oldCover),"legacy cache not deleted");
}finally{Directory.Delete(coverTmp,true);}
