"""Separate research GUI, no player settings or artwork writes."""
import json, os, queue, threading, uuid
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bgm_relation_research import (load_inputs,build,sha,OBS,read_json,write_outputs,scan_local,acquire_samples)
ROOT=Path(__file__).resolve().parents[1]

def main():
    win=tk.Tk();win.title('SCSP V0.4.2.7-dev · BGM 原版资源关联专项研究');win.geometry('940x590');win.minsize(700,460)
    frame=ttk.Frame(win,padding=12);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1);frame.rowconfigure(5,weight=1)
    vals=[tk.StringVar() for _ in range(3)]
    for i,label in enumerate(('完整资源索引 JSON','Extractor 同版本输出 ZIP','本地资源根目录（可空，含 D）')):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w');ttk.Entry(frame,textvariable=vals[i]).grid(row=i,column=1,sticky='ew',padx=6,pady=4)
        def choose(i=i):
            v=filedialog.askopenfilename(filetypes=[('JSON' if i==0 else 'ZIP','*.json' if i==0 else '*.zip')]) if i<2 else filedialog.askdirectory()
            if v:vals[i].set(v)
        ttk.Button(frame,text='浏览…',command=choose).grid(row=i,column=2)
    ttk.Label(frame,text='仅研究证据；不替换播放器封面。先生成报告，可选择获取少量优先剧情样本。',wraplength=850).grid(row=3,column=0,columnspan=3,sticky='w',pady=4)
    bar=ttk.Frame(frame);bar.grid(row=4,column=0,columnspan=3,sticky='w');log=tk.Text(frame,wrap='word',state='disabled');log.grid(row=5,column=0,columnspan=3,sticky='nsew',pady=5)
    status=tk.StringVar(value='请选择同版本索引及提取结果');ttk.Label(frame,textvariable=status,wraplength=850).grid(row=6,column=0,columnspan=3,sticky='w')
    ev=queue.Queue();busy=False;last=None;buttons=[];cancel=threading.Event();closing=False
    def say(s):ev.put(('log',str(s)))
    def add(s):log.configure(state='normal');log.insert('end',str(s)+'\n');log.see('end');log.configure(state='disabled')
    def outdir():return ROOT/'data'/'bgm-relation'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8])
    def get_paths():
        p,z,r=[v.get().strip() for v in vals]
        if not p or not z or not Path(p).is_file() or not Path(z).is_file():raise ValueError('请选择完整索引和提取结果 ZIP')
        roots=[Path(r).resolve()] if r else []
        if roots and not (roots[0]/'D').is_dir():raise ValueError('本地资源根目录必须包含 D 子目录')
        return Path(p),Path(z),roots
    def start(fn):
        nonlocal busy
        if busy:return
        busy=True;cancel.clear();status.set('执行中…')
        for b in buttons:b.configure(state='disabled')
        def work():
            try:ev.put(('done',fn()))
            except Exception as e:ev.put(('error',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def audit():
        p,z,roots=get_paths()
        def work():
            index,digest,manifest,names,master,loc,runway=load_inputs(p,z)
            report=build(index,names,master,loc,runway,read_json(OBS));report.update(index_sha256=digest,extractor_sha256=sha(z),extractor_version=manifest['parserVersion'],observations_sha256=sha(OBS))
            if roots:report['local_scan']=scan_local(report,index,roots)
            o=outdir();write_outputs(report,o);return (o,report,p,z,roots)
        start(work)
    def acquire():
        if last is None:raise ValueError('请先生成关联报告')
        p,z,roots=get_paths();_,report,oldp,oldz,oldroots=last
        if (p,z,roots)!=(oldp,oldz,oldroots):raise ValueError('输入路径变化，请重新生成报告')
        s=report['summary']
        if not messagebox.askyesno('确认独立样本获取',f"仅获取首批 {s['priority_files']} 个剧情候选，{s['priority_bytes']} 字节，写入独立研究目录，不写游戏目录。\n确认有权访问这些资源？\n不自动应用任何封面。是否继续？"):return
        def work():
            try:
                import lz4.frame, cryptography  # Fail before network if decoder dependencies missing.
            except ImportError as ex:raise ValueError('缺少可选研究依赖；请运行 Setup_BGM_Relation_Research.bat，再启动研究工具') from ex
            if sha(p)!=report['index_sha256'] or sha(z)!=report['extractor_sha256']:raise ValueError('输入内容变化，请重新生成报告')
            index=read_json(p);o=outdir();d=o/'samples';o.mkdir(parents=True)
            result=acquire_samples(report,index,d,roots,say,cancel,confirmed=True)
            new=dict(report);new['sample_download']=result;new['local_scan']=scan_local(new,index,roots+[d],True)
            target=o/'report';write_outputs(new,target);return (target,new,p,z,roots)
        start(work)
    def openout():
        if last is None:raise ValueError('尚未生成报告')
        if os.name=='nt':os.startfile(last[0])
        else:add(last[0])
    def safe(fn):
        try:fn()
        except Exception as ex:messagebox.showerror('操作失败',str(ex))
    for title,fn in [('生成关联报告',audit),('获取优先样本并扫描',acquire),('打开输出目录',openout)]:
        b=ttk.Button(bar,text=title,command=lambda fn=fn:safe(fn));b.pack(side='left',padx=3);buttons.append(b)
    ttk.Button(bar,text='取消样本下载',command=cancel.set).pack(side='left',padx=3)
    def close():
        nonlocal closing
        if busy:
            if messagebox.askyesno('任务执行中','请求取消下载并在任务结束后关闭？本地扫描不会强制中断。'):closing=True;cancel.set()
        else:win.destroy()
    win.protocol('WM_DELETE_WINDOW',close)
    def poll():
        nonlocal busy,last
        try:
            while True:
                kind,value=ev.get_nowait()
                if kind=='log':add(value);continue
                busy=False
                if closing:win.destroy();return
                for b in buttons:b.configure(state='normal')
                if kind=='error':status.set('任务未完成');add(value);messagebox.showerror('研究任务未完成',value)
                else:
                    last=value;o,r,*_=last;add(json.dumps(r['summary'],ensure_ascii=False,indent=2))
                    if 'local_scan' in r:add('本地扫描：'+str(r['local_scan']['counts'])+'；字节命中 '+str(r['local_scan']['literal_hits']))
                    add('输出：'+str(o));status.set('报告已保存，未应用任何候选封面')
        except queue.Empty:pass
        win.after(100,poll)
    win.after(100,poll);win.mainloop()
if __name__=='__main__':main()
