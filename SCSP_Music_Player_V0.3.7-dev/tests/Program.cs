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
