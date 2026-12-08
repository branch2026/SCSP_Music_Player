"""Independent research UI; all network actions explicit, output isolated."""
import json, os, queue, threading, uuid, shutil
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import bgm_public_cover_research as research
from music_index import read_json
ROOT=Path(__file__).resolve().parents[1]

def main():
    research.preflight()
    win=tk.Tk();win.title('SCSP V0.4.2.7.2.1-dev · BGM 原版公共封面专项研究');win.geometry('1100x660');win.minsize(760,480)
    frame=ttk.Frame(win,padding=10);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1);frame.rowconfigure(4,weight=1)
    values=[tk.StringVar() for _ in range(3)]
    for i,label in enumerate(('完整资源索引 JSON（必选）','已有资源根目录（可空，含 D）','旧 candidate-assets.zip（可空）')):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w');ttk.Entry(frame,textvariable=values[i]).grid(row=i,column=1,sticky='ew',padx=6,pady=3)
        def choose(i=i):
            v=filedialog.askdirectory() if i==1 else filedialog.askopenfilename(filetypes=[('JSON','*.json')] if i==0 else [('ZIP','*.zip')])
            if v:values[i].set(v)
        ttk.Button(frame,text='浏览…',command=choose).grid(row=i,column=2)
    bar=ttk.Frame(frame);bar.grid(row=3,column=0,columnspan=3,sticky='ew',pady=4)
    log=tk.Text(frame,wrap='word',state='disabled');log.grid(row=4,column=0,columnspan=2,sticky='nsew');sb=ttk.Scrollbar(frame,command=log.yview);sb.grid(row=4,column=2,sticky='ns');log.configure(yscrollcommand=sb.set)
    status=tk.StringVar(value='不需要 Master Data Extractor。先扫描索引及已有 Bundle，再选择获取缺失项。');ttk.Label(frame,textvariable=status,wraplength=1000).grid(row=5,column=0,columnspan=3,sticky='w')
    ev=queue.Queue();cancel=threading.Event();busy=False;last=None;buttons=[];closing=False
    def add(s):log.configure(state='normal');log.insert('end',str(s)+'\n');log.see('end');log.configure(state='disabled')
    def paths():
        a,b,c=[v.get().strip() for v in values];p=Path(a);roots=[Path(b).resolve()] if b else [];legacy=Path(c) if c else None
        if not a or not p.is_file():raise ValueError('请选择资源索引 JSON')
        if roots and not (roots[0]/'D').is_dir():raise ValueError('本地资源根必须含 D')
        if legacy and not legacy.is_file():raise ValueError('旧 ZIP 不存在')
        return p.resolve(),roots,legacy.resolve() if legacy else None
    def start(fn):
        nonlocal busy
        if busy:return
        busy=True;cancel.clear();status.set('执行中…')
        for b in buttons:b.configure(state='disabled')
        def work():
            try:ev.put(('done',fn()))
            except Exception as e:ev.put(('error',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def say(s):ev.put(('log',s))
    def scan():
        p,roots,legacy=paths()
        def work():
            plan=research.plan(read_json(p));o=ROOT/'data'/'bgm-public-cover'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);o.mkdir(parents=True)
            r=research.scan(plan,roots+research.history_roots(o.parent),o/'report',legacy,say);return o,r,(p,roots,legacy)
        start(work)
    def fetch():
        if last is None:raise ValueError('先扫描')
        o,r,old=last;p,roots,legacy=paths()
        if (p,roots,legacy)!=old:raise ValueError('输入变化，请重新扫描')
        todo=[row for row,rec in zip(r['rows'],r['records']) if rec['status']!='inspected']
        if not todo:raise ValueError('本轮候选已检查，无缺失项')
        size=sum(row['entry']['size'] for row in todo)
        if not messagebox.askyesno('确认获取',f'仅获取尚未成功检查的 {len(todo)} 项（{size/1048576:.2f} MiB，实际缺失量可能更少）。已有历史解包 Bundle 仅作为旧证据，不等于验证当前原始文件。确认有权访问？'):return
        def work():
            fresh=research.plan(read_json(p))
            if fresh['resource_version']!=r['resource_version'] or fresh['rows']!=r['rows']:raise ValueError('索引计划已变化，请重新扫描')
            subset=dict(fresh,rows=todo);d=o/'samples'
            try:result=research.acquire(subset,d,roots+[x for x in research.history_roots(o.parent) if x!=d],say,cancel)
            except Exception as ex:result={'incomplete':True,'error':str(ex)};say('获取未完成：'+str(ex))
            newroots=roots+research.history_roots(o.parent)
            final=research.scan(fresh,newroots,o/('report-after-'+uuid.uuid4().hex[:8]),legacy,say)
            (o/'download_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return o,final,old
        start(work)
    def openout():
        if last is None:raise ValueError('尚未生成报告')
        if os.name=='nt':os.startfile(last[0])
        else:add(last[0])
    def package():
        if last is None:raise ValueError('尚未生成报告')
        p=shutil.make_archive(str(last[0])+'-upload','zip',root_dir=last[0]);add('交接包：'+p)
    def safe(fn):
        try:fn()
        except Exception as ex:messagebox.showerror('操作失败',str(ex))
    for label,fn in [('扫描索引及已有资源',scan),('获取缺失并检查',fetch),('打开研究目录',openout),('打包研究结果',package)]:
        b=ttk.Button(bar,text=label,command=lambda fn=fn:safe(fn));b.pack(side='left',padx=4);buttons.append(b)
    ttk.Button(bar,text='取消下载',command=cancel.set).pack(side='left',padx=4)
    def close():
        nonlocal closing
        if busy:
            if messagebox.askyesno('执行中','请求取消下载并在任务完成后关闭？'):closing=True;cancel.set()
        else:win.destroy()
    win.protocol('WM_DELETE_WINDOW',close)
    def poll():
        nonlocal busy,last
        try:
            while True:
                k,v=ev.get_nowait()
                if k=='log':add(v);continue
                busy=False
                if closing:win.destroy();return
                for b in buttons:b.configure(state='normal')
                if k=='error':status.set('未完成');add(v);messagebox.showerror('研究失败',v)
                else:
                    last=v;o,r,_=v;add(json.dumps(r['summary'],ensure_ascii=False));add(json.dumps(r['observations'],ensure_ascii=False));add(json.dumps(r['object_summary'],ensure_ascii=False));add('输出：'+str(o));status.set('已保存对象引用、支持格式的图片预览和 Bundle；没有自动应用封面。')
        except queue.Empty:pass
        win.after(100,poll)
    win.after(100,poll);win.mainloop()
if __name__=='__main__':main()
