"""BGM candidate acquisition and exact-track audition, separate from the stable player."""
import os, queue, threading, json, uuid, sys
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bgm_candidates import make_plan, acquire, collect_candidates, tracks, export_track_csv, decode_track
from music_index import read_json
from scsp_download import write_json
from target_download import root_path

ROOT=Path(__file__).resolve().parents[1]

def main():
    win=tk.Tk();win.title('SCSP V0.4.2.7-dev · BGM 原版资源研究增强');win.geometry('1050x730');win.minsize(760,560)
    frame=ttk.Frame(win,padding=10);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1);frame.rowconfigure(6,weight=1)
    values=[tk.StringVar() for _ in range(5)];values[4].set(str(ROOT/'data'/'bgm-candidates'))
    for i,label in enumerate(['资源索引 JSON','BGM_research.json（已有报告）','游戏资源目录（可空，含 D）','独立音乐目录（含 D）','候选下载目录（独立）']):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w');ttk.Entry(frame,textvariable=values[i]).grid(row=i,column=1,sticky='ew',padx=8,pady=3)
        def choose(i=i):
            v=filedialog.askopenfilename(filetypes=[('JSON','*.json')]) if i<2 else filedialog.askdirectory()
            if v:values[i].set(v)
        ttk.Button(frame,text='浏览…',command=choose).grid(row=i,column=2)
    tabs=ttk.Notebook(frame);tabs.grid(row=6,column=0,columnspan=3,sticky='nsew',pady=5)
    ct=ttk.Frame(tabs);tt=ttk.Frame(tabs);tabs.add(ct,text='候选原版资源');tabs.add(tt,text='全部 BGM 音轨');ct.columnconfigure(0,weight=1);ct.rowconfigure(1,weight=1);tt.columnconfigure(0,weight=1);tt.rowconfigure(1,weight=1)
    cb=ttk.Frame(ct);cb.grid(row=0,column=0,columnspan=2,sticky='ew');tb=ttk.Frame(tt);tb.grid(row=0,column=0,columnspan=2,sticky='ew')
    candidates=ttk.Treeview(ct,columns=('name','state','bytes'),show='headings',selectmode='browse');trackview=ttk.Treeview(tt,columns=('bank','kind','n','name','seconds'),show='headings',selectmode='browse')
    for tree,parent,cols in [(candidates,ct,[('name','资源名称',340),('state','状态',170),('bytes','字节',90)]),(trackview,tt,[('bank','音频包',220),('kind','来源',55),('n','音轨',55),('name','内部名称',340),('seconds','秒',80)])]:
        for key,title,width in cols:tree.heading(key,text=title);tree.column(key,width=width)
        tree.grid(row=1,column=0,sticky='nsew');scroll=ttk.Scrollbar(parent,command=tree.yview);scroll.grid(row=1,column=1,sticky='ns');tree.configure(yscrollcommand=scroll.set)
    status=tk.StringVar(value='先选择索引；已有研究报告可直接导入，无需重复探测。');ttk.Label(frame,textvariable=status,wraplength=970).grid(row=7,column=0,columnspan=3,sticky='w')
    ev=queue.Queue();stop=threading.Event();busy=False;plan_state=None;items=[];image_report=None;image_out=None;last=None;buttons=[];on_result=None
    def output():
        p=ROOT/'data'/'bgm-research'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);p.mkdir(parents=True);return p
    def inputs():
        idx,rpt,g,m,d=[v.get().strip() for v in values]
        if not Path(idx).is_file():raise ValueError('请选择资源索引')
        roots=[Path(x).resolve() for x in (g,m) if x]
        if any(not (r/'D').is_dir() for r in roots):raise ValueError('资源目录必须包含 D 子目录')
        return Path(idx),rpt,roots,Path(d).absolute()
    def log(s):
        if s.startswith('DOWNLOAD '):
            a=json.loads(s[9:]);s=f"下载 {a['done']}/{a['files']} · {a['bytes']/1048576:.2f}/{a['total']/1048576:.2f} MiB · {a['average']/1048576:.2f} MiB/s"
        elif s.startswith('FILE '):return
        ev.put(('log',s))
    def start(fn,done):
        nonlocal busy,on_result
        if busy:return
        busy=True;on_result=done;stop.clear()
        for b in buttons:b.configure(state='disabled')
        status.set('正在执行…')
        def run():
            try:ev.put(('done',fn()))
            except Exception as ex:ev.put(('error',str(ex)))
        threading.Thread(target=run,daemon=True).start()
    def showplan(v):
        nonlocal plan_state,image_report
        plan_state=v;image_report=None;p=v[3]
        candidates.delete(*candidates.get_children())
        for i,r in enumerate(p['rows']):candidates.insert('','end',iid=str(i),values=(r['entry']['name'],r['state'],r['entry']['size']))
        status.set(f"候选 {p['files']}；待获取 {p['missing']}；冲突 {p['conflict']}；{p['bytes']/1048576:.2f} MiB。类型66仅原始大小/可选哈希校验。")
    def inspect_job():
        idx,_,roots,d=inputs();d=root_path(d,None)
        def run():
            index=read_json(idx);p,_=make_plan(index,d,roots);return idx,roots,d,p
        start(run,showplan)
    def fetch():
        if plan_state is None:raise ValueError('请先检查候选资源')
        idx,_,roots,d=inputs();oldidx,oldroots,oldd,p=plan_state
        if (idx,roots,d.resolve())!=(oldidx,oldroots,oldd.resolve()):raise ValueError('路径已变化，请重新检查')
        if p['conflict']:raise ValueError('存在冲突文件；不覆盖')
        if not p['missing']:status.set('没有缺失候选');return
        if not messagebox.askyesno('确认获取',f"仅获取索引中的 {p['missing']} 项缺失候选（{p['bytes']/1048576:.2f} MiB），写入独立目录。\n请确认你有权访问和使用这些资源。\n是否继续？"):return
        def run():
            index=read_json(idx);result=acquire(index,d,roots,p,log,stop);o=output();write_json(o/'candidate_download.json',result);return o,result
        def done(v):
            nonlocal last,plan_state
            last,result=v;plan_state=None;status.set(f"成功 {result['downloaded']}，跳过 {result['skipped']}，失败 {result['failed']}，未处理 {result['remaining']}。请重新检查候选。")
        start(run,done)
    def extract():
        idx,_,roots,d=inputs()
        if (d/'D').is_dir():roots=roots+[d.resolve()]
        if not roots:raise ValueError('请选择本地资源目录')
        def run():
            from bgm_research import inspect
            r=inspect(read_json(idx));o=output();r=collect_candidates(r,roots,o,ROOT/'app'/'SCSPMusicPlayer.exe',log,stop);return o,r
        def done(v):
            nonlocal last,image_report,image_out,plan_state
            last,image_report=v;image_out=last;plan_state=None;candidates.delete(*candidates.get_children())
            for i,c in enumerate(image_report['candidates']):candidates.insert('','end',iid=str(i),values=(c['entry']['name'],'可预览' if c.get('preview') else c.get('local_status','未处理'),c['entry']['size']))
            status.set(f"已提取 {sum(bool(c.get('preview')) for c in image_report['candidates'])} 张候选图片。图集/Prefab 原始包和主数据见报告；未确认封面。")
        start(run,done)
    def preview():
        if not image_report or not candidates.selection():raise ValueError('先提取并选中候选图片')
        c=image_report['candidates'][int(candidates.selection()[0])]
        if not c.get('preview'):raise ValueError(c.get('preview_error','该项没有直接 PNG 预览；请检查导出资源'))
        img=tk.PhotoImage(file=str(image_out/c['preview']));factor=max(1,(max(img.width(),img.height())+599)//600);img=img.subsample(factor,factor)
        top=tk.Toplevel(win);top.title(c['entry']['name']+'（未确认封面）');lab=ttk.Label(top,image=img);lab.image=img;lab.pack()
    def load_tracks():
        idx,rpt,_,_=inputs()
        if not Path(rpt).is_file():raise ValueError('请选择已有 BGM_research.json')
        def run():return tracks(read_json(rpt),read_json(idx))
        def done(v):
            nonlocal items
            items=v;trackview.delete(*trackview.get_children())
            for i,t in enumerate(items):trackview.insert('','end',iid=str(i),values=(t['code'],t['kind'].upper(),t['subsong'],t['name'],round(t['seconds'],2) if isinstance(t['seconds'],(int,float)) else ''))
            status.set(f'已导入 {len(items)} 条音轨记录；保留变体，未进行内容去重。')
        start(run,done)
    def csv_out():
        nonlocal last
        if not items:raise ValueError('请先导入音轨')
        last=output();export_track_csv(items,last/'BGM_tracks.csv');status.set('已导出 CSV：'+str(last))
    def stop_audio():
        if os.name=='nt':
            import winsound
            winsound.PlaySound(None,0)
    def audition():
        if os.name!='nt':raise ValueError('试听仅支持 Windows')
        if not trackview.selection():raise ValueError('请选择音轨')
        _,_,roots,_=inputs();t=items[int(trackview.selection()[0])];stop_audio()
        def run():
            o=output();return o,decode_track(t,roots,ROOT/'tools'/'vgmstream'/'vgmstream-cli.exe',o)
        def done(v):
            nonlocal last
            last,wav=v
            if stop.is_set():status.set('已取消试听；输出文件保留在报告目录');return
            import winsound
            winsound.PlaySound(str(wav),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT);status.set('正在试听：'+t['name']+'；WAV：'+str(wav))
        start(run,done)
    def safe(fn):
        def wrapped():
            try:fn()
            except Exception as ex:messagebox.showerror('研究',str(ex))
        return wrapped
    for parent,label,fn in [(cb,'检查候选',inspect_job),(cb,'获取缺失资源（4并发）',fetch),(cb,'提取候选',extract),(cb,'预览图片',preview),(tb,'导入音轨报告',load_tracks),(tb,'试听选中音轨',audition),(tb,'导出音轨 CSV',csv_out)]:
        b=ttk.Button(parent,text=label,command=safe(fn));b.pack(side='left',padx=3,pady=4);buttons.append(b)
    ttk.Button(tb,text='停止试听',command=safe(stop_audio)).pack(side='left')
    bottom=ttk.Frame(frame);bottom.grid(row=8,column=0,columnspan=3,sticky='ew')
    ttk.Button(bottom,text='取消任务',command=lambda:(stop.set(),status.set('已请求取消；等待当前操作结束'))).pack(side='left')
    ttk.Button(bottom,text='打开报告目录',command=safe(lambda:os.startfile(str(last)) if last else None)).pack(side='left',padx=5)
    def close():
        if busy:stop.set();status.set('任务停止后可关闭');return
        stop_audio();win.destroy()
    ttk.Button(bottom,text='关闭',command=close).pack(side='right');win.protocol('WM_DELETE_WINDOW',close)
    def tick():
        nonlocal busy
        while True:
            try:k,v=ev.get_nowait()
            except queue.Empty:break
            if k=='log':status.set(v);continue
            busy=False
            for b in buttons:b.configure(state='normal')
            if k=='error':status.set(v);messagebox.showerror('研究',v)
            else:
                try:on_result(v)
                except Exception as ex:status.set(str(ex));messagebox.showerror('研究',str(ex))
        win.after(100,tick)
    win.after(100,tick);win.mainloop()
if __name__=='__main__':main()
