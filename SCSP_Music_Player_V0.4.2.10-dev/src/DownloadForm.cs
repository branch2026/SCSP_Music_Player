// Adapted from Gakumas Music Player V0.1.4.3-dev src/DownloadForm.cs (GPL-3.0). SCSP protocol kept separate.
using System.Text.Json;
namespace SCSPMusicPlayer;
internal sealed class DownloadForm : Form {
    readonly TextBox index=new(){Dock=DockStyle.Fill}, local=new(){Dock=DockStyle.Fill}, dest=new(){Dock=DockStyle.Fill};
    readonly string protectedGameRoot;
    readonly CheckedListBox categories=new(){Dock=DockStyle.Fill,CheckOnClick=true};
    readonly TextBox log=new(){Dock=DockStyle.Fill,Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Vertical};
    readonly ComboBox workers=new(){DropDownStyle=ComboBoxStyle.DropDownList,Width=65};
    readonly ProgressBar bar=new(){Dock=DockStyle.Fill,Maximum=1000};
    readonly Label stats=new(){Dock=DockStyle.Fill,AutoEllipsis=true,Text="实时速度：— | 平均速度：— | 已用：— | 剩余：—"};
    readonly Label progress=new(){Dock=DockStyle.Fill,AutoEllipsis=true,Text="先选择索引、目录及类别，然后检查下载计划。"};
    readonly Button preview=new(){Text="检查下载计划",AutoSize=true}, start=new(){Text="开始下载",AutoSize=true}, cancel=new(){Text="取消任务",AutoSize=true,Enabled=false}, close=new(){Text="关闭",AutoSize=true};
    readonly List<Control> inputs=new(); CancellationTokenSource? work; bool closing;
    static readonly string[] Keys={"audio","instrumental","bgm","cover","runway"};
    static readonly string[] Names={"偶像演唱歌曲（ACB / AWB）","伴奏音乐（Instrumental）","背景音乐（BGM）","歌曲封面（AssetBundle）","SHINY RUNWAY（ACB / AWB）"};
    public string IndexPath=>index.Text.Trim(); public string LocalPath=>local.Text.Trim(); public string Destination=>dest.Text.Trim();
    public bool DownloadAttempted{get;private set;}
    public string UsedIndex{get;private set;}=""; public string UsedLocal{get;private set;}=""; public string UsedDestination{get;private set;}="";
    void RememberPaths(){DownloadAttempted=true;UsedIndex=IndexPath;UsedLocal=LocalPath;UsedDestination=Destination;}
    public DownloadForm(string gameRoot){
        protectedGameRoot=gameRoot;
        Text="SCSP Music Player · 定向资源下载";Width=850;Height=690;MinimumSize=new Size(650,550);StartPosition=FormStartPosition.CenterParent;
        // Each download session starts blank; main-window settings are independent.
        index.Text=local.Text=dest.Text=string.Empty;
        var layout=new TableLayoutPanel{Dock=DockStyle.Fill,Padding=new Padding(12),ColumnCount=3,RowCount=11};
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute,120));layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute,90));
        foreach(var h in new[]{36,36,36,135,32,24})layout.RowStyles.Add(new RowStyle(SizeType.Absolute,h));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent,100));layout.RowStyles.Add(new RowStyle(SizeType.Absolute,26));layout.RowStyles.Add(new RowStyle(SizeType.Absolute,26));layout.RowStyles.Add(new RowStyle(SizeType.Absolute,26));layout.RowStyles.Add(new RowStyle(SizeType.Absolute,40));
        void AddRow(int row,string title,TextBox field,Action browse){layout.Controls.Add(new Label{Text=title,AutoSize=true,Anchor=AnchorStyles.Left},0,row);layout.Controls.Add(field,1,row);var b=new Button{Text="浏览…",Dock=DockStyle.Fill};b.Click+=(_,_)=>browse();layout.Controls.Add(b,2,row);inputs.Add(field);inputs.Add(b);}
        AddRow(0,"资源索引 JSON",index,()=>{using var d=new OpenFileDialog{Filter="JSON|*.json"};if(d.ShowDialog(this)==DialogResult.OK)index.Text=d.FileName;});
        void Folder(TextBox field){using var d=new FolderBrowserDialog();if(Directory.Exists(field.Text))d.SelectedPath=field.Text;if(d.ShowDialog(this)==DialogResult.OK)field.Text=d.SelectedPath;}
        AddRow(1,"游戏目录（可空）",local,()=>Folder(local));AddRow(2,"独立下载目录",dest,()=>Folder(dest));
        void Full(Control c,int row){layout.Controls.Add(c,0,row);layout.SetColumnSpan(c,3);}
        for(int i=0;i<Names.Length;i++)categories.Items.Add(Names[i],i is 0 or 3);Full(categories,3);inputs.Add(categories);
        var concurrency=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false};
        workers.Items.AddRange(new object[]{1,2,4});workers.SelectedIndex=2;
        concurrency.Controls.AddRange(new Control[]{new Label{Text="并发任务数",AutoSize=true,Margin=new Padding(0,7,5,0)},workers,new Label{Text="默认4；如遇网络限制可改为1或2",AutoSize=true,Margin=new Padding(8,7,0,0)}});Full(concurrency,4);inputs.Add(workers);
        Full(new Label{Text="任务记录 / 容量预估（只下载所选缺失资源，不写游戏目录）",AutoSize=true},5);Full(log,6);Full(bar,7);Full(progress,8);Full(stats,9);
        var buttons=new FlowLayoutPanel{Dock=DockStyle.Fill,FlowDirection=FlowDirection.LeftToRight};buttons.Controls.AddRange(new Control[]{preview,start,cancel,close});Full(buttons,10);Controls.Add(layout);
        preview.Click+=async(_,_)=>await Execute(false);start.Click+=async(_,_)=>await Execute(true);cancel.Click+=(_,_)=>{work?.Cancel();cancel.Enabled=false;progress.Text="正在取消任务并清理临时文件…";};close.Click+=(_,_)=>Close();
        FormClosing+=(_,e)=>{if(work!=null){e.Cancel=true;closing=true;work.Cancel();}};
    }
    void AddLog(string s){if(log.TextLength>250000)log.Clear();log.AppendText(s.Replace("\r\n","\n").Replace("\r","\n").Replace("\n",Environment.NewLine)+Environment.NewLine);}
    List<string> Args(string command){
        if(!File.Exists(IndexPath))throw new InvalidOperationException("请选择有效索引 JSON");if(Destination.Length==0)throw new InvalidOperationException("请选择独立下载目录");
        if(LocalPath.Length>0&&!Directory.Exists(Path.Combine(LocalPath,"D")))throw new InvalidOperationException("游戏目录不存在；可清空后仅下载到独立目录");
        if(categories.CheckedIndices.Count==0)throw new InvalidOperationException("至少选择一个类别");
        var a=new List<string>{command,"--index",Path.GetFullPath(IndexPath),"--dest",Path.GetFullPath(Destination),"--game-root",protectedGameRoot,"--workers",((int)workers.SelectedItem!).ToString(System.Globalization.CultureInfo.InvariantCulture)};if(LocalPath.Length>0)a.AddRange(new[]{"--local",Path.GetFullPath(LocalPath)});a.Add("--categories");foreach(int i in categories.CheckedIndices)a.Add(Keys[i]);return a;
    }
    static string Rate(double n)=>n>=1048576?$"{n/1048576:F2} MiB/s":$"{n/1024:F1} KiB/s";
    static string Clock(double seconds){if(!double.IsFinite(seconds)||seconds<0||seconds>TimeSpan.MaxValue.TotalSeconds-1)return "—";var t=TimeSpan.FromSeconds(seconds);return $"{(long)t.TotalHours:D2}:{t.Minutes:D2}:{t.Seconds:D2}";}
    void OnProgress(string line){
        if(work==null||work.IsCancellationRequested)return;
        if(line.StartsWith("DOWNLOAD ")){
            try{
                using var d=JsonDocument.Parse(line[9..]);var x=d.RootElement;
                long bytes=x.GetProperty("bytes").GetInt64(),max=x.GetProperty("total").GetInt64();
                int done=x.GetProperty("done").GetInt32(),late=x.GetProperty("late").GetInt32(),total=x.GetProperty("files").GetInt32();
                double pct=max>0?Math.Clamp(100.0*bytes/max,0,100):100;
                bar.Style=ProgressBarStyle.Blocks;bar.Value=(int)(pct*10);
                progress.Text=$"下载进度 {pct:F1}% | 完成 {done}/{total} | 新增跳过 {late} | {bytes/1048576.0:F2}/{max/1048576.0:F2} MiB | 并发 {x.GetProperty("active").GetInt32()} | {x.GetProperty("name").GetString()}";
                var eta=x.GetProperty("eta");stats.Text=$"实时速度：{Rate(x.GetProperty("speed").GetDouble())} | 平均速度：{Rate(x.GetProperty("average").GetDouble())} | 已用：{Clock(x.GetProperty("elapsed").GetDouble())} | 剩余：{(eta.ValueKind==JsonValueKind.Null?"—":Clock(eta.GetDouble()))}";
                return;
            }catch(JsonException){return;}
        }
        AddLog(line);
    }
    static string Bytes(long n)=>$"{n:N0} 字节（{n/1048576.0:N2} MiB）";
    string Summary(JsonElement e){
        int total=e.GetProperty("files").GetInt32(), existing=e.GetProperty("existing").GetInt32(), localCount=e.GetProperty("local_existing").GetInt32();
        var groups=e.GetProperty("category_groups");
        int Count(string key)=>groups.TryGetProperty(key,out var value)?value.GetInt32():0;
        var lines=new List<string>{
            $"游戏版本：{e.GetProperty("game_version").GetString()}",
            $"资源版本：{e.GetProperty("resource_version").GetString()}",
            $"音乐包组：{e.GetProperty("songs").GetInt32()}（歌曲 {Count("audio")} | 伴奏 {Count("instrumental")} | BGM {Count("bgm")} | RUNWAY {Count("runway")}）"};
        var breakdown=e.GetProperty("category_files");
        for(int i=0;i<Keys.Length;i++)if(breakdown.TryGetProperty(Keys[i],out var b))
            lines.Add($"{Names[i]}：共 {b.GetProperty("total").GetInt32()} 文件，跳过 {b.GetProperty("skip").GetInt32()}，待下载 {b.GetProperty("pending").GetInt32()}，冲突 {b.GetProperty("conflict").GetInt32()}（{Bytes(b.GetProperty("pending_bytes").GetInt64())}）");
        lines.Add($"资源文件：{total} | 游戏目录已有：{localCount} | 独立目录已有：{existing-localCount}");
        lines.Add($"合计待下载：{e.GetProperty("missing").GetInt32()} | 冲突：{e.GetProperty("conflict").GetInt32()}");
        lines.Add($"预计下载：{Bytes(e.GetProperty("bytes").GetInt64())}");
        lines.Add($"全部所选资源：{Bytes(e.GetProperty("total_bytes").GetInt64())}");
        lines.Add($"SHA-256 覆盖：{e.GetProperty("sha256").GetInt32()}/{total}（无哈希时仅大小及资源头检查）");
        lines.Add($"并发任务数：{workers.SelectedItem}");
        return string.Join(Environment.NewLine,lines);
    }

    async Task Execute(bool download){
        if(work!=null)return;bool attemptedThisTask=false;
        var fileEvents=new System.Collections.Concurrent.ConcurrentQueue<JsonElement>();
        JsonElement? savedPlan=null;JsonElement? savedResult=null;
        string outcome="未完成";
        try{
            var args=Args("plan");work=new CancellationTokenSource();foreach(var c in inputs)c.Enabled=false;preview.Enabled=start.Enabled=false;cancel.Enabled=true;bar.Style=ProgressBarStyle.Marquee;bar.MarqueeAnimationSpeed=30;
            var current=work!;var p=new Progress<string>(line=>{if(work==current&&!current.IsCancellationRequested)OnProgress(line);});Action<string> reportProgress=s=>{
                if(s.StartsWith("FILE ")){try{using var detail=JsonDocument.Parse(s[5..]);fileEvents.Enqueue(detail.RootElement.Clone());}catch(JsonException){}return;}
                ((IProgress<string>)p).Report(s);
            };
            log.Clear();stats.Text="实时速度：— | 平均速度：— | 已用：— | 剩余：—";progress.Text="正在检查资源索引及已有文件…";var raw=await IndexEngine.RunDownload(args,work.Token,reportProgress);work.Token.ThrowIfCancellationRequested();using var doc=JsonDocument.Parse(raw);var plan=doc.RootElement;var summary=Summary(plan);savedPlan=plan.Clone();AddLog(summary);bar.Style=ProgressBarStyle.Blocks;bar.Value=0;
            foreach(var issue in plan.GetProperty("issues").EnumerateArray())AddLog("未规划："+issue.GetProperty("code").GetString()+" | "+issue.GetProperty("error").GetString());
            foreach(var row in plan.GetProperty("resources").EnumerateArray())if(row.GetProperty("state").GetString()=="conflict")AddLog("[冲突] "+row.GetProperty("name").GetString());
            if(plan.GetProperty("conflict").GetInt32()>0){progress.Text="存在冲突文件，拒绝下载。请检查或更换目录。";return;}
            if(!download){progress.Text="计划检查完成（未联网下载）";return;}
            if(plan.GetProperty("missing").GetInt32()==0){progress.Text="没有待下载资源。";RememberPaths();attemptedThisTask=true;outcome="无需下载";return;}
            if(MessageBox.Show(this,summary+"\n\n确认下载？仅在有权访问和使用时下载。不会覆盖冲突文件。", "确认下载",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return;
            // Bind the confirmation to the exact catalog and selected resources.
            args[0]="download";args.AddRange(new[]{"--expected",plan.GetProperty("fingerprint").GetString()??throw new InvalidDataException("缺少计划确认值")});RememberPaths();attemptedThisTask=true;progress.Text="正在重新确认下载计划…";
            raw=await IndexEngine.RunDownload(args,work.Token,reportProgress);work.Token.ThrowIfCancellationRequested();using var result=JsonDocument.Parse(raw);var r=result.RootElement;savedResult=r.Clone();
            foreach(var e in r.GetProperty("errors").EnumerateArray())AddLog(e.GetProperty("name").GetString()+" | "+e.GetProperty("error").GetString());
            var text=$"下载成功 {r.GetProperty("downloaded").GetInt32()}，失败 {r.GetProperty("failed").GetInt32()}，未处理 {r.GetProperty("remaining").GetInt32()}，原有文件跳过 {r.GetProperty("skipped").GetInt32()}";
            AddLog(text);progress.Text=text;outcome=r.GetProperty("remaining").GetInt32()==0&&r.GetProperty("failed").GetInt32()==0&&r.GetProperty("errors").GetArrayLength()==0?"已完成":"未全部完成";if(outcome=="已完成")bar.Value=1000;
        }catch(OperationCanceledException){outcome="已取消";AddLog("已取消；已验证完成的文件保留，再次执行会跳过。若网络阻塞导致强制退出，可能残留 .part 文件。");progress.Text="已取消";}catch(Exception ex){outcome="任务失败";AddLog(ex.Message);progress.Text="任务失败";}finally{work?.Dispose();work=null;foreach(var c in inputs)c.Enabled=true;preview.Enabled=start.Enabled=true;cancel.Enabled=false;bar.Style=ProgressBarStyle.Blocks;if(attemptedThisTask){try{var folder=Path.Combine(PortablePaths.Root,"data","downloads");Directory.CreateDirectory(folder);var stem=Path.Combine(folder,"SCSP_download_"+DateTime.Now.ToString("yyyyMMdd_HHmmss")+"_"+Guid.NewGuid().ToString("N"));
                File.WriteAllText(stem+".txt",log.Text);
                File.WriteAllText(stem+".json",JsonSerializer.Serialize(new{outcome,plan=savedPlan,result=savedResult,observedFiles=fileEvents.ToArray(),note="取消或强制退出时逐文件记录可能不完整；以重新检查资源为准。"},new JsonSerializerOptions{WriteIndented=true}));}catch(Exception ex){AddLog("日志保存失败："+ex.Message);}}if(closing)Close();}
    }
}
