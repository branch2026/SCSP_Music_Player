using System.Text.Json;
using NAudio.Wave;
namespace SCSPMusicPlayer;
public sealed class MainForm:Form {
    readonly TextBox root=new(){Width=450}, search=new(){Width=220};
    readonly ComboBox category=new(){DropDownStyle=ComboBoxStyle.DropDownList,Width=185};
    readonly CheckBox extractCovers=new(){Text="提取封面",AutoSize=true,Checked=true};
    readonly CheckBox repeat=new(){Text="单曲循环",AutoSize=true,Checked=false,Margin=new Padding(4,8,4,0)};
    readonly SongGrid grid=new(){Dock=DockStyle.Fill};
    readonly Label status=new(){AutoSize=true,Text="尚未扫描"}, countLabel=new(){AutoSize=true}, now=new(){AutoSize=true,Text="未选择歌曲"}, time=new(){AutoSize=true,Text="00:00 / 00:00"};
    readonly PictureBox currentCover=new(){Width=66,Height=66,SizeMode=PictureBoxSizeMode.Zoom,BackColor=Color.Gainsboro};
    readonly TrackBar seek=new(){Minimum=0,Maximum=1000,TickStyle=TickStyle.None,Dock=DockStyle.Top,Height=30};
    readonly TrackBar volume=new(){Minimum=0,Maximum=100,Value=70,TickStyle=TickStyle.None,Width=115};
    readonly Audio audio=new(); readonly System.Windows.Forms.Timer timer=new(){Interval=250};
    readonly CancellationTokenSource lifetime=new(); CancellationTokenSource? scanCancellation;
    readonly Button cancelScan=new(){Text="取消索引",AutoSize=true,Height=30,Enabled=false};
    readonly ProgressBar scanBar=new(){Width=120,Height=15,Style=ProgressBarStyle.Marquee,MarqueeAnimationSpeed=0,Visible=false}; readonly string cache=PortablePaths.SessionTemp;
    List<Song> songs=new(), filtered=new(); LibraryResult? report; string? indexReport; Song? selected; string? prepared; string decoder="", lastIndex="", lastNames="", downloadRoot="", downloadIndex=""; string? settingsWarning; bool busy,dragging,closing; readonly List<Control> actions=new();
    public MainForm(){
        Text="SCSP Music Player | V0.4.2.10-dev · RUNWAY 自动关联"; Width=1120;Height=800;MinimumSize=new Size(820,560);StartPosition=FormStartPosition.CenterScreen; Font=new Font("Microsoft YaHei UI",9);
        root.Text=string.Empty;
        decoder=Path.Combine(AppContext.BaseDirectory,"tools","vgmstream","vgmstream-cli.exe");
        bool bundledDecoderAvailable=File.Exists(decoder);
        var settingsPath=PlayerSettings.PathName;var legacySettings=Path.Combine(AppContext.BaseDirectory,"config","settings.json");
        var saved=PlayerSettings.Load(!File.Exists(settingsPath)&&File.Exists(legacySettings)?legacySettings:settingsPath,out settingsWarning);
        if(saved.ResourceRoot!=null)root.Text=saved.ResourceRoot;
        lastIndex=saved.IndexPath;lastNames=saved.NamesPath;downloadRoot=saved.DownloadRoot;downloadIndex=saved.DownloadIndexPath;
        if(!File.Exists(decoder)&&File.Exists(saved.Decoder))decoder=saved.Decoder;
        volume.Value=saved.Volume;repeat.Checked=saved.Repeat;extractCovers.Checked=saved.ExtractCovers;
        var top=new FlowLayoutPanel{Dock=DockStyle.Top,AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,Padding=new Padding(8),WrapContents=true,AutoScroll=false};
        // V0.4.2.10-dev: hide legacy manual manifest/report entry points; keep their methods intact.
        top.Controls.AddRange(new Control[]{new Label{Text="资源目录",AutoSize=true,Margin=new Padding(0,8,5,0)},root,Button("浏览…",ChooseRoot),Button("导入资源索引",ImportIndex),cancelScan,scanBar,extractCovers,Button("歌曲名称表…",ChooseNames)});
        // Only expose the original recovery entry point if the bundled executable is missing at startup.
        if(!bundledDecoderAvailable)top.Controls.Add(Button("解码器…",ChooseDecoder));
        top.Controls.AddRange(new Control[]{Button("定向下载…",OpenDownload),Button("独立资源目录…",ChooseExtra)});
        var filter=new FlowLayoutPanel{Dock=DockStyle.Top,Height=40,Padding=new Padding(8,3,8,0),WrapContents=false};
        category.Items.AddRange(new object[]{"全部音乐 / All","偶像演唱歌曲 / Music","伴奏 / Instrumental","背景音乐 / BGM","SHINY RUNWAY"});category.SelectedIndex=0;
        filter.Controls.AddRange(new Control[]{new Label{Text="搜索 / ID",AutoSize=true,Margin=new Padding(0,7,5,0)},search,new Label{Text="分类",AutoSize=true,Margin=new Padding(8,7,5,0)},category,countLabel});
        var bottom=new Panel{Dock=DockStyle.Bottom,Height=120,Padding=new Padding(10),AutoScroll=false};
        var controls=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=true,AutoScroll=false};
        // Keep a long title from consuming an entire row; full title is still in status.
        now.MaximumSize=new Size(220,0);
        controls.Controls.AddRange(new Control[]{currentCover,now,Button("播放 / 继续",Play),Button("暂停",Pause),repeat,time,new Label{Text="音量",AutoSize=true,Margin=new Padding(6,9,0,0)},volume,Button("导出 WAV",ExportOne),Button("批量导出",ExportAll)});
        bottom.Controls.Add(controls);bottom.Controls.Add(seek);
        // Measure the actual wrapping controls, including margins and DPI-scaled sizes.
        // Never scroll the transport; grow/shrink its host instead. Guard nested layout.
        bool sizingBottom=false;
        void FitBottom(){
            if(sizingBottom||IsDisposed||bottom.ClientSize.Width<=bottom.Padding.Horizontal)return;
            sizingBottom=true;
            try{
                int available=bottom.ClientSize.Width-bottom.Padding.Horizontal;
                int needed=controls.GetPreferredSize(new Size(available,0)).Height;
                int height=bottom.Padding.Vertical+seek.Height+needed+4;
                if(bottom.Height!=height)bottom.Height=height;
            }finally{sizingBottom=false;}
        }
        bottom.SizeChanged+=(_,_)=>FitBottom();
        controls.Layout+=(_,_)=>FitBottom();
        Shown+=(_,_)=>FitBottom();
        DpiChanged+=(_,_)=>{if(IsHandleCreated&&!IsDisposed)BeginInvoke(new Action(FitBottom));};
        var footer=new Panel{Dock=DockStyle.Bottom,Height=27,Padding=new Padding(8,4,0,0)};footer.Controls.Add(status);
        Controls.Add(grid);Controls.Add(bottom);Controls.Add(footer);Controls.Add(filter);Controls.Add(top);
        grid.SongSelected+=s=>{if(!busy)SelectSong(s);};
        grid.SongClicked+=HandleSongClick;
        grid.SongActivated+=s=>{if(!busy){SelectSong(s);Play();}};
        search.TextChanged+=(_,_)=>Filter();category.SelectedIndexChanged+=(_,_)=>Filter();volume.ValueChanged+=(_,_)=>audio.Volume(volume.Value/100f);
        seek.MouseDown+=(_,e)=>{if(e.Button==MouseButtons.Left)dragging=true;};
        seek.MouseUp+=(_,e)=>{if(e.Button==MouseButtons.Left&&dragging){dragging=false;SeekToSlider();}};
        seek.Scroll+=(_,_)=>{if(!dragging&&!seek.Capture)SeekToSlider();};
        seek.ValueChanged+=(_,_)=>{if(dragging){var d=audio.Duration;time.Text=$"{Format(TimeSpan.FromTicks((long)(d.Ticks*seek.Value/1000.0)))} / {Format(d)}";}};
        timer.Tick+=(_,_)=>{
            if(dragging||closing)return;
            try{
                var action=audio.PollEnd(repeat.Checked);
                if(selected!=null&&!busy){
                    if(action==EndAction.Repeat)status.Text="单曲循环："+selected.Title;
                    else if(action==EndAction.Finished)status.Text="播放结束："+selected.Title;
                    else if(action==EndAction.Failed)status.Text="播放失败："+(audio.LastError?.Message??selected.Title);
                }
                var d=audio.Duration;var pos=audio.Position;
                time.Text=$"{Format(pos)} / {Format(d)}";
                seek.Value=d.TotalSeconds>0?Math.Clamp((int)(1000*pos.TotalSeconds/d.TotalSeconds),0,1000):0;
            }catch(Exception ex){if(!audio.Loaded)prepared=null;status.Text="播放处理失败："+ex.Message;}
        };timer.Start();
        cancelScan.Click+=(_,_)=>{scanCancellation?.Cancel();cancelScan.Enabled=false;status.Text="正在取消索引…";};
        Shown+=(_,_)=>{status.Text=settingsWarning??(File.Exists(lastIndex)?"已恢复设置；导入资源索引时会预选上次的文件。":"请设置游戏资源目录或独立资源目录，再导入资源索引 JSON。");};
        FormClosing+=(_,e)=>{if(busy){e.Cancel=true;closing=true;lifetime.Cancel();status.Text="正在取消任务…";return;}timer.Stop();SaveSettings();audio.Dispose();currentCover.Image?.Dispose();lifetime.Dispose();};
    }
    void SaveSettings(){
        try{new PlayerSettings{ResourceRoot=root.Text.Trim(),IndexPath=lastIndex,NamesPath=lastNames,DownloadRoot=downloadRoot,DownloadIndexPath=downloadIndex,Decoder=decoder,Volume=volume.Value,Repeat=repeat.Checked,ExtractCovers=extractCovers.Checked}.Save(PlayerSettings.PathName);}
        catch(Exception ex){MessageBox.Show(this,"无法保存设置："+ex.Message,"SCSP Music Player",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
    }
    void Pause(){audio.Pause();if(selected!=null&&audio.State==PlaybackState.Paused)status.Text="暂停："+selected.Title;}
    void SeekToSlider(){if(!audio.Loaded||busy)return;try{audio.Seek(seek.Value/1000.0);var d=audio.Duration;time.Text=$"{Format(audio.Position)} / {Format(d)}";if(selected!=null){if(audio.State==PlaybackState.Paused)status.Text="暂停："+selected.Title;else if(audio.Ended)status.Text="播放结束："+selected.Title;else if(audio.State==PlaybackState.Playing)status.Text="播放："+selected.Title;else status.Text="已定位："+selected.Title;}}catch(Exception ex){if(!audio.Loaded)prepared=null;Error(ex);}}
    static string Format(TimeSpan t)=>$"{(int)t.TotalMinutes:00}:{t.Seconds:00}";
    Button Button(string label,Action click){var b=new Button{Text=label,AutoSize=true,Height=30};b.Click+=(_,_)=>{if(!busy)try{click();}catch(Exception ex){Error(ex);}};actions.Add(b);return b;}
    void Error(Exception e){status.Text="操作失败："+e.Message.Split('\n')[0];MessageBox.Show(this,e.Message,"SCSP Music Player",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
    async Task Run(Func<Task> f){if(busy)return;busy=true;foreach(var c in actions)c.Enabled=false;grid.Enabled=false;root.Enabled=false;seek.Enabled=false;category.Enabled=false;search.Enabled=false;try{await f();}catch(OperationCanceledException){status.Text="已取消";}catch(Exception e){if(!closing)Error(e);}finally{busy=false;foreach(var c in actions)c.Enabled=true;grid.Enabled=true;root.Enabled=true;seek.Enabled=true;category.Enabled=true;search.Enabled=true;if(closing)Close();}}
    // Adapted from Gakumas V0.1.4.3-dev: download dialog is independent of main root.
    static bool HasResources(string path)=>!string.IsNullOrWhiteSpace(path)&&Directory.Exists(Path.Combine(path,"D"));
    void ChooseExtra(){
        using var d=new FolderBrowserDialog{Description="选择独立资源目录（包含 D 子目录；可与游戏目录合并读取）"};
        if(Directory.Exists(downloadRoot))d.SelectedPath=downloadRoot;
        if(d.ShowDialog(this)==DialogResult.OK){
            if(!HasResources(d.SelectedPath)){MessageBox.Show(this,"请选择包含 D 子目录的资源根目录。");return;}
            downloadRoot=d.SelectedPath;status.Text="独立资源目录："+downloadRoot+"；请重新导入索引。";
        }
    }
    async void OpenDownload(){
        using var form=new DownloadForm(root.Text.Trim());form.ShowDialog(this);
        if(!form.DownloadAttempted)return;
        downloadIndex=form.UsedIndex;
        if(HasResources(form.UsedDestination))downloadRoot=form.UsedDestination;
        if(HasResources(form.UsedLocal))root.Text=form.UsedLocal;
        if(File.Exists(downloadIndex)&&(HasResources(root.Text.Trim())||HasResources(downloadRoot))&&MessageBox.Show(this,"是否立即刷新歌曲列表（合并游戏目录和独立资源目录）？","下载资源",MessageBoxButtons.YesNo)==DialogResult.Yes)await LoadIndex(downloadIndex);
    }
    void ChooseRoot(){using var d=new FolderBrowserDialog{Description="选择 SCSP 本地数据或已提取音乐目录"};if(Directory.Exists(root.Text))d.SelectedPath=root.Text;if(d.ShowDialog()==DialogResult.OK)root.Text=d.SelectedPath;}
    async void Scan(int maxFiles=int.MaxValue){
        var path=root.Text.Trim();if(!Directory.Exists(path)){Error(new DirectoryNotFoundException(path));return;}
        await Run(async()=>{
            using var cts=CancellationTokenSource.CreateLinkedTokenSource(lifetime.Token);scanCancellation=cts;
            cancelScan.Enabled=true;scanBar.Visible=true;scanBar.MarqueeAnimationSpeed=30;
            var clock=System.Diagnostics.Stopwatch.StartNew();
            var progress=new Progress<ScanProgress>(p=>{
                if(scanCancellation!=cts||cts.IsCancellationRequested)return;
                status.Text=$"{p.Stage} | 已扫描 {p.Files:N0} | 候选 {p.Hits:N0} | 错误 {p.Errors:N0} | {clock.Elapsed:hh\\:mm\\:ss} | {Path.GetFileName(p.Path)}";
            });
            try{
                status.Text="开始只读扫描…";
                var result=await Task.Run(()=>Library.Scan(path,cts.Token,progress,maxFiles));
                cts.Token.ThrowIfCancellationRequested();
                report=result;songs=result.Songs;ResetSelection();Filter();
                status.Text=$"{(result.Scan.IsPartial?"快速诊断（部分结果）":"扫描完成")}：{result.Scan.Files:N0} 文件；音频候选 {songs.Count:N0}；图片 {result.Images:N0}；错误 {result.Scan.Errors}；耗时 {clock.Elapsed:hh\\:mm\\:ss}。";
            }finally{scanCancellation=null;cancelScan.Enabled=false;scanBar.MarqueeAnimationSpeed=0;scanBar.Visible=false;}
        });
    }
    async void ImportIndex(){
        if(!HasResources(root.Text.Trim())&&!HasResources(downloadRoot)){Error(new DirectoryNotFoundException("请先设置包含 D 子目录的游戏资源目录或独立资源目录"));return;}
        using var d=new OpenFileDialog{Filter="资源索引 JSON|*.json",FileName="scsp-index.json",Title="选择 SCSP 资源索引 JSON"};
        if(File.Exists(lastIndex)){d.InitialDirectory=Path.GetDirectoryName(lastIndex)!;d.FileName=Path.GetFileName(lastIndex);}
        if(d.ShowDialog()!=DialogResult.OK)return;
        await LoadIndex(d.FileName);
    }
    async Task LoadIndex(string index){
        var gameRoot=HasResources(root.Text.Trim())?root.Text.Trim():"";var extra=HasResources(downloadRoot)?downloadRoot:"";
        if(gameRoot.Length==0&&extra.Length==0){Error(new DirectoryNotFoundException("资源目录不可用"));return;}
        var folder=Path.GetDirectoryName(index)!;var names=File.Exists(lastNames)?lastNames:Path.Combine(folder,"song-names.json");
        if(!File.Exists(names)&&MessageBox.Show(this,"未找到同目录 song-names.json。是否选择名称表？选择否将只显示内部代码。","歌曲名称",MessageBoxButtons.YesNo)==DialogResult.Yes){using var nd=new OpenFileDialog{Filter="歌曲名称 JSON|*.json",FileName="song-names.json"};if(nd.ShowDialog()==DialogResult.OK)names=nd.FileName;}
        await Run(async()=>{
            using var cts=CancellationTokenSource.CreateLinkedTokenSource(lifetime.Token);scanCancellation=cts;cancelScan.Enabled=true;scanBar.Visible=true;scanBar.MarqueeAnimationSpeed=30;
            var output=Path.Combine(AppContext.BaseDirectory,"data",Guid.NewGuid().ToString("N"));Directory.CreateDirectory(output);
            var manifest=Path.Combine(output,"scsp_music_library.json");var rep=Path.Combine(output,"SCSP_index_report.json");
            var args=new List<string>{"index","--root",gameRoot,"--index",index,"--output",manifest,"--report",rep,"--covers",Path.Combine(AppContext.BaseDirectory,"cache","jackets")};if(File.Exists(names))args.AddRange(new[]{"--names",names});if(extra.Length>0)args.AddRange(new[]{"--extra-root",extra});
            args.Add("--skip-covers"); bool withCovers=extractCovers.Checked;
            var progress=new Progress<string>(line=>{if(scanCancellation==cts&&!cts.IsCancellationRequested)status.Text=line;});
            try{status.Text="读取资源索引（不遍历 D 目录）…";await IndexEngine.Run(args,cts.Token,line=>((IProgress<string>)progress).Report(line));cts.Token.ThrowIfCancellationRequested();
                var list=Library.LoadManifest(manifest);
                if(withCovers){
                    try{list=await Task.Run(()=>NativeCovers.Apply(list,rep,Path.Combine(AppContext.BaseDirectory,"cache","jackets"),cts.Token,line=>((IProgress<string>)progress).Report(line)),cts.Token);}
                    catch(Exception ex) when(ex is not OperationCanceledException){MessageBox.Show(this,"封面处理失败，仍可播放音乐。\n"+ex.Message,"封面诊断",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
                }
                cts.Token.ThrowIfCancellationRequested();songs=list;indexReport=rep;lastIndex=index;if(File.Exists(names))lastNames=names;ResetSelection();Filter();status.Text=$"索引完成：{songs.Count} 项；BGM {songs.Count(s=>s.Category=="bgm")}；RUNWAY {songs.Count(s=>s.Category=="runway")}。";
                using var diag=JsonDocument.Parse(File.ReadAllText(rep));var issues=diag.RootElement.GetProperty("issues").EnumerateArray().Select(x=>x.GetString()).ToList();if(issues.Count>0)MessageBox.Show(this,string.Join("\n",issues),"数据关联提示",MessageBoxButtons.OK,MessageBoxIcon.Information);
            }finally{scanCancellation=null;cancelScan.Enabled=false;scanBar.MarqueeAnimationSpeed=0;scanBar.Visible=false;}
        });
    }
    void ImportManifest(){using var d=new OpenFileDialog{Filter="歌曲清单|*.json"};if(d.ShowDialog()!=DialogResult.OK)return;var items=Library.LoadManifest(d.FileName);songs=items;ResetSelection();Filter();status.Text=$"已导入 {songs.Count} 首清单音频。";}
    async void ChooseNames(){
        using var d=new OpenFileDialog{Filter="歌曲名称 JSON|*.json",FileName="song-names.json",Title="选择歌曲名称表（独立于资源索引）"};
        if(File.Exists(lastNames)){d.InitialDirectory=Path.GetDirectoryName(lastNames)!;d.FileName=Path.GetFileName(lastNames);}
        if(d.ShowDialog(this)!=DialogResult.OK)return;
        // Validate shape before replacing a remembered file.
        try{using var doc=JsonDocument.Parse(File.ReadAllText(d.FileName));var n=doc.RootElement;
            if(n.ValueKind!=JsonValueKind.Object||!n.TryGetProperty("songs",out var table)||table.ValueKind!=JsonValueKind.Object||
               !n.TryGetProperty("game_version",out var gv)||gv.ValueKind!=JsonValueKind.String||
               !n.TryGetProperty("resource_version",out var rv)||rv.ValueKind!=JsonValueKind.String)throw new InvalidDataException("无效的歌曲名称表");
        }catch(Exception ex){Error(ex);return;}
        lastNames=d.FileName;status.Text="已设置歌曲名称表："+Path.GetFileName(lastNames);
        if(File.Exists(lastIndex)&&(HasResources(root.Text.Trim())||HasResources(downloadRoot)))await LoadIndex(lastIndex);
    }
    void ChooseDecoder(){using var d=new OpenFileDialog{Filter="vgmstream CLI|vgmstream-cli.exe|EXE|*.exe"};if(d.ShowDialog()==DialogResult.OK){decoder=d.FileName;status.Text="解码器："+decoder;}}
    void SaveReport(){if(indexReport!=null&&File.Exists(indexReport)){using var indexDialog=new SaveFileDialog{Filter="JSON|*.json",FileName="SCSP_index_report_v042.json"};if(indexDialog.ShowDialog()==DialogResult.OK){File.Copy(indexReport,indexDialog.FileName,true);status.Text="已保存索引报告";}return;}if(report==null){MessageBox.Show(this,"请先扫描。");return;}using var d=new SaveFileDialog{Filter="JSON|*.json",FileName="SCSP_scan_v042.json"};if(d.ShowDialog()==DialogResult.OK){File.WriteAllText(d.FileName,JsonSerializer.Serialize(report,Library.Json));status.Text="已保存扫描报告（含本地路径）。";}}
    void Filter(){var q=search.Text.Trim();filtered=songs.Where(s=>Library.Matches(s,q,Math.Max(0,category.SelectedIndex))).ToList();Render();}
    static Image? LoadImage(string? path){if(path==null)return null;try{using var im=Image.FromFile(path);return new Bitmap(im,160,160);}catch{return null;}}
    void Render(){grid.SetSongs(songs,filtered);countLabel.Text=$"共 {filtered.Count} 项";}
    void ResetSelection(){audio.Close();prepared=null;selected=null;now.Text="未选择歌曲";currentCover.Image?.Dispose();currentCover.Image=null;}
    void SelectSong(Song s){if(selected==s)return;ResetSelection();selected=s;now.Text=s.Title.Length>28?s.Title[..28]+"…":s.Title;currentCover.Image=LoadImage(s.Cover);status.Text="已选择："+s.Title;}
    void HandleSongClick(Song s){
        if(busy||closing||selected==s)return;
        // Capture the old playback state BEFORE SelectSong closes the old audio.
        bool wasPlaying=audio.State==PlaybackState.Playing;
        try{SelectSong(s);if(wasPlaying)Play();}catch(Exception ex){Error(ex);}
    }
    async Task<string> Prepare(Song s)=>await Audio.Prepare(s,decoder,cache,lifetime.Token);
    async void Play(){if(selected==null){MessageBox.Show(this,"请先选择一首歌曲。");return;}var s=selected;await Run(async()=>{if(prepared==null){status.Text="正在准备音频…";var input=await Prepare(s);audio.Open(input,volume.Value/100f);prepared=input;}try{audio.Play();status.Text="播放："+s.Title;}catch{if(!audio.Loaded)prepared=null;throw;}});}
    static string SafeName(string name){foreach(char c in Path.GetInvalidFileNameChars())name=name.Replace(c,'_');name=name.Trim().TrimEnd('.');return name.Length==0?"song":name.Length>110?name[..110]:name;}
    static string Unique(string dir,string name){var path=Path.Combine(dir,SafeName(name)+".wav");int i=2;while(File.Exists(path))path=Path.Combine(dir,SafeName(name)+$"_{i++}.wav");return path;}
    async void ExportOne(){if(selected==null){MessageBox.Show(this,"请选择歌曲。");return;}var s=selected;using var d=new SaveFileDialog{Filter="WAV PCM 16-bit|*.wav",FileName=SafeName(s.Title)+".wav",OverwritePrompt=true};if(d.ShowDialog()!=DialogResult.OK)return;var dest=d.FileName;if(File.Exists(dest)){Error(new IOException("为保护已有文件，请选择新文件名。"));return;}if(string.Equals(Path.GetFullPath(dest),Path.GetFullPath(s.Audio),StringComparison.OrdinalIgnoreCase)){Error(new IOException("不能覆盖源文件"));return;}await Run(async()=>{var input=prepared??await Prepare(s);await Task.Run(()=>ExportSafe(input,dest));status.Text="导出完成："+dest;});}
    static void ExportSafe(string input,string dest){if(string.Equals(Path.GetFullPath(input),Path.GetFullPath(dest),StringComparison.OrdinalIgnoreCase))throw new IOException("不能覆盖输入音频");var temp=dest+"."+Guid.NewGuid().ToString("N")+".tmp";try{Audio.Export(input,temp);File.Move(temp,dest,false);}finally{if(File.Exists(temp))File.Delete(temp);}}
    async void ExportAll(){var list=filtered.ToList();if(list.Count==0)return;if(MessageBox.Show(this,$"确定导出当前列表中的 {list.Count} 项音乐？", "批量导出",MessageBoxButtons.YesNo)!=DialogResult.Yes)return;using var d=new FolderBrowserDialog();if(d.ShowDialog()!=DialogResult.OK)return;var dir=d.SelectedPath;await Run(async()=>{int ok=0;var failures=new List<string>();foreach(var s in list){lifetime.Token.ThrowIfCancellationRequested();status.Text=$"导出 {ok+failures.Count+1}/{list.Count}：{s.Title}";try{var input=await Prepare(s);await Task.Run(()=>ExportSafe(input,Unique(dir,s.Title)));ok++;}catch(Exception e)when(e is not OperationCanceledException){failures.Add(s.Id+" | "+s.Audio+" | "+e.Message);}}if(failures.Count>0)File.WriteAllLines(Path.Combine(dir,"SCSP_export_errors_"+Guid.NewGuid().ToString("N")+".txt"),failures);status.Text=$"批量导出：成功 {ok}，失败 {failures.Count}。";});}
    void SaveManifest(){using var d=new SaveFileDialog{Filter="JSON|*.json",FileName="scsp_music_manifest.json"};if(d.ShowDialog()!=DialogResult.OK)return;File.WriteAllText(d.FileName,JsonSerializer.Serialize(songs,Library.Json));status.Text="歌曲清单已保存（含本地路径）。";}
    async void ImportCovers(){using var d=new FolderBrowserDialog{Description="选择已提取的歌曲封面目录"};if(d.ShowDialog()!=DialogResult.OK)return;var dir=d.SelectedPath;await Run(async()=>{var index=await Task.Run(()=>ResourceScan.Scan(dir,lifetime.Token).Hits.Where(h=>h.Kind=="Image").GroupBy(h=>Library.Key(h.Path)).ToDictionary(g=>g.Key,g=>g.Select(h=>h.Path).ToList()));int count=0;for(int i=0;i<songs.Count;i++){var s=songs[i];if(s.Cover==null&&index.TryGetValue(s.Id.ToLowerInvariant(),out var paths)&&paths.Count==1){songs[i]=s with{Cover=paths[0],Evidence="文件名匹配（待核验）"};count++;}}ResetSelection();Filter();status.Text=$"补充封面 {count} 张（名称候选，尚未核验）。";});}
}
