"""Explicit candidate-only acquisition; reuse bounded SCSP transport, no guessed cover mapping."""
import hashlib, json, threading, tempfile, csv, re
from pathlib import Path
from collections import Counter
import scsp_download as core
import target_download as td
from bgm_research import inspect, locate, export_candidates, probe_banks
from music_index import read_json, KEY, payload
from decode_bank import decode

TYPES={('png',1),('spriteatlas',1),('prefab',1),('bytes',66)}

def validate(e):
    if (e['type'],e['resource_type']) not in TYPES:raise ValueError('不支持的研究候选类型')
    if not KEY.fullmatch(e['file']) or core.real_name(e)!=e['file']:raise ValueError('候选资源键不符')
    if type(e['size']) is not int or not 0<e['size']<=core.MAX_FILE:raise ValueError('大小超限')
    if e.get('sha256') and not re.fullmatch(r'[0-9a-fA-F]{64}',e['sha256']):raise ValueError('无效 SHA-256')

def header(e,head):
    validate(e)
    # Type 66 is encrypted raw data: no plaintext signature asserted.
    if e['resource_type']==66:return
    if e['type']=='png':td.valid_header(e,head)
    elif not head[4:].startswith(b'UnityFS\0'):raise ValueError('候选资源不是 UnityFS')

def state(root,e):
    validate(e);p=td.dest_path(root,e)
    if not p.exists():return 'missing'
    if not p.is_file() or p.stat().st_size!=e['size']:return 'conflict'
    try:
        with p.open('rb') as f:
            header(e,f.read(16));f.seek(0)
            if e.get('sha256') and hashlib.file_digest(f,'sha256').hexdigest().lower()!=e['sha256'].lower():return 'conflict'
    except (ValueError,OSError):return 'conflict'
    return 'existing'

def make_plan(index,dest,roots=()):
    report=inspect(index);rows=[];seen={}
    for c in report['candidates']:
        e=c['entry'];validate(e);k=e['file']
        if k in seen:
            if seen[k]!=e:raise ValueError('重复资源键元数据冲突')
            continue
        seen[k]=e;s=state(dest,e)
        if s=='missing' and any(state(root,e)=='existing' for root in roots):s='local'
        rows.append(dict(entry=e,state=s))
    counts=Counter(r['state'] for r in rows)
    return dict(game_version=index['game_version'],resource_version=index['resource_version'],rows=rows,files=len(rows),missing=counts['missing'],existing=counts['existing']+counts['local'],conflict=counts['conflict'],bytes=sum(r['entry']['size'] for r in rows if r['state']=='missing'),total_bytes=sum(r['entry']['size'] for r in rows)),report

def acquire(index,dest,roots,expected,progress,stop,workers=4):
    dest=td.root_path(dest,None)
    for r in roots:
        r=r.resolve()
        if dest==r or dest.is_relative_to(r) or r.is_relative_to(dest):raise ValueError('研究下载目录不可与已有资源目录重叠')
    plan,report=make_plan(index,dest,roots)
    if plan!=expected:raise ValueError('计划已变化，请重新检查')
    # Already available in either input root: recheck through state callback.
    def combined(root,e):
        s=state(root,e)
        return 'existing' if s=='missing' and any(state(r,e)=='existing' for r in roots) else s
    return td.execute(plan,dest,progress,cancel=stop,workers=workers,state_check=combined,header_check=header)

def tracks(report,index):
    if report.get('state')!='complete' or not report.get('all_tracks_requested'):raise ValueError('请选择已完成的逐音轨报告')
    if any(report.get(k)!=index.get(k) for k in ('game_version','resource_version')):raise ValueError('报告与资源索引版本不同')
    # Re-resolve entries from the current index; do not trust report paths or metadata blindly.
    current={e['id']:e for e in index['entries'] if e['type'] in ('acb','awb')}
    from music_index import bank_category
    result=[];seen=set()
    for b in report['banks']:
        code=b['code']; entries={}
        for e in b['entries']:
            actual=current.get(e['id'])
            if actual is None or actual!=e or bank_category(actual)!='bgm' or Path(actual['name']).stem.casefold()!=code:raise ValueError('报告音频资源与索引不符')
            if e['type'] in entries:raise ValueError('音频包歧义')
            entries[e['type']]=actual
        for p in b['probes']:
            kind=Path(p['source']).suffix.lower()[1:]
            if kind not in entries or p['source']!=code+'.'+kind:raise ValueError('报告音频来源无效')
            for t in p['tracks']:
                n=t['subsong'];key=(code,kind,n)
                if key in seen or type(n)is not int or not 1<=n<=10000:raise ValueError('重复或无效音轨编号')
                seen.add(key);result.append(dict(code=code,kind=kind,subsong=n,name=t.get('name') or f'{code} [{kind.upper()} {n}]',seconds=t.get('duration_seconds'),entries=entries))
    return result

def export_track_csv(items,path):
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['bank','source','subsong','internal_name','seconds'])
        for t in items:w.writerow([t['code'],t['kind'],t['subsong'],t['name'],t['seconds']])

def decode_track(t,roots,decoder,out):
    # ACB and AWB ordinals are independent. No fallback to the other format.
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='track-',dir=out) as tmp:
        for kind,e in t['entries'].items():
            p=locate(roots,e)
            if p is None:raise ValueError('缺少原始音频：'+e['name'])
            (Path(tmp)/(t['code']+'.'+kind)).write_bytes(payload(p,e))
        src=Path(tmp)/(t['code']+'.'+t['kind']);target=out/(t['code']+'_'+t['kind']+'_'+str(t['subsong'])+'.wav')
        if target.exists():raise ValueError('输出已存在，拒绝覆盖')
        return decode(decoder,src,t['subsong'],target,target.with_suffix('.json'),allow_fallback=False)


def collect_candidates(report,roots,out,extractor,progress,stop):
    """Export original payloads; use the existing native texture decoder only on named images."""
    import subprocess
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    export_candidates(report,roots,out,progress,stop)
    previews=out/'preview';previews.mkdir(exist_ok=True)
    for c in report['candidates']:
        if stop.is_set():break
        e=c['entry'];p=locate(roots,e)
        if p is None:continue
        try:
            if e['resource_type']==66:
                # Raw master data for subsequent authorized parser investigation.
                d=out/'master-raw';d.mkdir(exist_ok=True);target=d/Path(e['name']).name
                data=p.read_bytes();validate(e)
                if len(data)!=e['size'] or (e.get('sha256') and hashlib.sha256(data).hexdigest().lower()!=e['sha256'].lower()):raise ValueError('主数据校验失败')
                with target.open('xb') as f:f.write(data)
                c['raw_export']=str(target.relative_to(out));continue
            if e['type']!='png' or not c.get('exported'):continue
            src=out/c['exported'];dest=previews/(e['file']+'.png')
            if src.suffix=='.png':
                with dest.open('xb') as f:f.write(src.read_bytes())
            elif Path(extractor).is_file():
                p=subprocess.run([str(extractor),'--research-image',str(src),Path(e['name']).name,str(dest)],capture_output=True,timeout=60,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                if p.returncode or not dest.is_file():
                    dest.unlink(missing_ok=True);raise ValueError('原生纹理提取失败；可用 AssetStudio 检查导出的包')
            else:raise ValueError('尚未编译播放器；请先运行 Build_and_Start.bat，再提取')
            c['preview']=str(dest.relative_to(out));progress('候选图片：'+e['name'])
        except Exception as ex:c['preview_error']=str(ex);progress(e['name']+'：'+str(ex))
    report['state']='cancelled' if stop.is_set() else 'complete'
    core.write_json(out/'candidate_report.json',report)
    return report
