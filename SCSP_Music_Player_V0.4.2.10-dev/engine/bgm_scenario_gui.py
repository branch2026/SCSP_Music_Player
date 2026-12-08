"""Separate research GUI, no player settings or artwork writes."""
import json, os, queue, threading, uuid
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bgm_scenario_research import new_report,scan,acquire as acquire_data,write,select
ROOT=Path(__file__).resolve().parents[1]

def main():
    win=tk.Tk();win.title('SCSP V0.4.2.7.2-dev · BGM 剧情调用解析研究');win.geometry('1060x620');win.minsize(700,460)
    frame=ttk.Frame(win,padding=12);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1);frame.rowconfigure(5,weight=1)
    vals=[tk.StringVar() for _ in range(3)]
    for i,label in enumerate(('完整资源索引 JSON','Extractor 同版本输出 ZIP','本地资源根目录（可空，含 D）')):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w');ttk.Entry(frame,textvariable=vals[i]).grid(row=i,column=1,sticky='ew',padx=6,pady=4)
        def choose(i=i):
            v=filedialog.askopenfilename(filetypes=[('JSON' if i==0 else 'ZIP','*.json' if i==0 else '*.zip')]) if i<2 else filedialog.askdirectory()
            if v:vals[i].set(v)
        ttk.Button(frame,text='浏览…',command=choose).grid(row=i,column=2)
    ttk.Label(frame,text='仅研究证据；不替换播放器封面。可扫描本地样本，或明确确认后获取首批/全部剧情候选。',wraplength=850).grid(row=3,column=0,columnspan=3,sticky='w',pady=4)
    bar=ttk.Frame(frame);bar.grid(row=4,column=0,columnspan=3,sticky='w');log=tk.Text(frame,wrap='word',state='disabled');log.grid(row=5,column=0,columnspan=3,sticky='nsew',pady=5)
    status=tk.StringVar(value='请选择同版本索引及提取结果');ttk.Label(frame,textvariable=status,wraplength=850).grid(row=6,column=0,columnspan=3,sticky='w')
    ev=queue.Queue();busy=False;last=None;buttons=[];cancel=threading.Event();closing=False
    def say(s):ev.put(('log',str(s)))
    def add(s):log.configure(state='normal');log.insert('end',str(s)+'\n');log.see('end');log.configure(state='disabled')
    def outdir():return ROOT/'data'/'bgm-scenario'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8])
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
    scope=tk.StringVar(value='全部候选')
    ttk.Combobox(bar,textvariable=scope,values=('全部候选','首批样本'),state='readonly',width=10).pack(side='left',padx=3)
    def run_task(download=False):
        p,z,roots=get_paths();chosen='all' if scope.get()=='全部候选' else 'priority'
        if not download and not roots:raise ValueError('本地扫描请选择包含 D 的样本根目录')
        if download and not messagebox.askyesno('确认获取研究样本',('全部同编号候选（20006600 基线606项，672041字节；实际计划以日志为准）' if chosen=='all' else '首批优先样本（20006600 基线10项）')+'；先复用本地可解码文件，其余从 CDN 获取。写入新研究目录，不修改游戏文件。\n确认有权访问资源？是否继续？'):return
        def work():
            try:import lz4.frame, cryptography
            except ImportError as ex:raise ValueError('请先运行 Setup_BGM_Relation_Research.bat') from ex
            index,report=new_report(p,z);o=outdir();o.mkdir(parents=True)
            used=roots;result=None
            if download:
                say('获取计划：'+str(len(select(report,chosen)))+' 项')
                try:result=acquire_data(report,index,o/'samples',roots,chosen,say,cancel,confirmed=True)
                except Exception as ex:
                    if not (o/'samples'/'D').is_dir():raise
                    result=dict(incomplete=True,error=str(ex));say('获取未完成，保留现有样本并生成部分报告：'+str(ex))
                used=[o/'samples']
            r,m=scan(report,index,used,chosen,say)
            if result is not None:r['sample_download']=result
            write(r,m,o/'report');return o,r,p,z,roots
        start(work)
    def audit():run_task(False)
    def acquire():run_task(True)
    def openout():
        if last is None:raise ValueError('尚未生成报告')
        if os.name=='nt':os.startfile(last[0])
        else:add(last[0])
    def package():
        if last is None:raise ValueError('尚未生成报告')
        o=last[0]
        import shutil
        path=shutil.make_archive(str(o)+'-upload','zip',root_dir=o)
        add('交接包：'+path)
        if not (o/'samples').exists():add('本地扫描模式未复制原始样本；如需进一步分析请另外提供原始样本。')
    def safe(fn):
        try:fn()
        except Exception as ex:messagebox.showerror('操作失败',str(ex))
    for title,fn in [('本地结构解析',audit),('获取并解析',acquire),('打开研究根目录',openout),('打包报告及样本',package)]:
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
                    if 'sample_download' in r:add('获取结果：'+str({k:v for k,v in r['sample_download'].items() if k!='results'}))
                    add('输出：'+str(o));status.set('报告已保存（含缺失/失败状态），未应用任何候选封面')
        except queue.Empty:pass
        win.after(100,poll)
    win.after(100,poll);win.mainloop()
if __name__=='__main__':main()
