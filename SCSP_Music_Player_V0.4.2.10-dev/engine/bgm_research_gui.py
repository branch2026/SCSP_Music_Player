"""Separate research window: keeps the tested WinForms playback code untouched."""
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bgm_research import run_research

ROOT=Path(__file__).resolve().parents[1]

def main():
    win=tk.Tk();win.title('SCSP Music Player V0.4.2.7-dev · BGM 原版资源研究');win.geometry('920x600');win.minsize(720,460)
    frame=ttk.Frame(win,padding=12);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1);frame.rowconfigure(7,weight=1)
    paths=[tk.StringVar() for _ in range(3)]
    for i,label in enumerate(['资源索引 JSON','游戏资源目录（可空，包含 D）','独立资源目录（可空，包含 D）']):
        ttk.Label(frame,text=label).grid(row=i,column=0,sticky='w',pady=4)
        ttk.Entry(frame,textvariable=paths[i]).grid(row=i,column=1,sticky='ew',padx=8)
        def pick(i=i):
            s=filedialog.askopenfilename(filetypes=[('JSON','*.json')]) if i==0 else filedialog.askdirectory()
            if s:paths[i].set(s)
        ttk.Button(frame,text='浏览…',command=pick).grid(row=i,column=2)
    probe=tk.BooleanVar(); all_tracks=tk.BooleanVar(); export=tk.BooleanVar()
    for i,(label,var) in enumerate([('定位并导出本地候选图片/AssetBundle（供检查）',export),('使用内置 r2168 探测 BGM ACB / AWB 音轨数量',probe),('读取每个子音轨元数据（较慢；不导出 WAV）',all_tracks)],3):
        ttk.Checkbutton(frame,text=label,variable=var).grid(row=i,column=0,columnspan=3,sticky='w')
    ttk.Label(frame,text='只读研究，不联网、不修改音乐列表；未验证图片不会成为封面。').grid(row=6,column=0,columnspan=3,sticky='w',pady=6)
    text=tk.Text(frame,wrap='word',state='disabled');text.grid(row=7,column=0,columnspan=2,sticky='nsew');scroll=ttk.Scrollbar(frame,command=text.yview);scroll.grid(row=7,column=2,sticky='ns');text.configure(yscrollcommand=scroll.set)
    bar=ttk.Frame(frame);bar.grid(row=8,column=0,columnspan=3,sticky='ew',pady=8);events=queue.Queue();stop=threading.Event();running=False;last=None
    def log(s):text.configure(state='normal');text.insert('end',s+'\n');text.see('end');text.configure(state='disabled')
    def start():
        nonlocal running,last
        if running:return
        index,*roots=[v.get().strip() for v in paths]
        if not Path(index).is_file():messagebox.showerror('研究','请选择资源索引 JSON');return
        opts=(probe.get() or all_tracks.get(),all_tracks.get(),export.get());running=True;last=None;stop.clear();go.configure(state='disabled');cancel.configure(state='normal');open_report.configure(state='disabled');log('开始研究…')
        def worker():
            try:events.put(('done',run_research(index,roots,ROOT/'data'/'bgm-research',*opts,progress=lambda s:events.put(('log',s)),stop=stop)))
            except Exception as e:events.put(('error',str(e)))
        threading.Thread(target=worker,daemon=True).start()
    def cancel_job():stop.set();log('已请求停止；等待当前索引扫描或解码器探测结束。')
    def close():
        if running:cancel_job();return
        win.destroy()
    def tick():
        nonlocal running,last
        while True:
            try:k,v=events.get_nowait()
            except queue.Empty:break
            if k=='log':log(v);continue
            running=False;go.configure(state='normal');cancel.configure(state='disabled')
            if k=='done':last=v;open_report.configure(state='normal');log('已保存研究报告（请查看报告状态）。')
            else:log('失败：'+v);messagebox.showerror('研究失败',v)
        win.after(100,tick)
    go=ttk.Button(bar,text='开始研究',command=start);go.pack(side='left');cancel=ttk.Button(bar,text='取消任务',command=cancel_job,state='disabled');cancel.pack(side='left',padx=8)
    open_report=ttk.Button(bar,text='打开报告目录',command=lambda:os.startfile(str(last)) if last else None,state='disabled');open_report.pack(side='left');ttk.Button(bar,text='关闭',command=close).pack(side='right')
    win.protocol('WM_DELETE_WINDOW',close);win.after(100,tick);win.mainloop()
if __name__=='__main__':main()
