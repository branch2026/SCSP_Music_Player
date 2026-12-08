"""SCSP targeted raw resource downloader (GPL-3.0).
Reference: scsp_download.py (SCSP-Resource-Downloader v0.1.6).
Only user-authorized resources; no authentication or access-control bypass.
"""
import argparse, hashlib, json, os, re, shutil, stat, sys, time, urllib.request, urllib.error, http.client, uuid
from collections import defaultdict, Counter, deque
import threading
from concurrent.futures import ThreadPoolExecutor, wait
from download_transport import create_transport
from pathlib import Path, PurePosixPath
import scsp_download as core
from music_index import KEY, cover_keys, read_json, version, bank_category, parent_code
from music_extensions import validated_runway, automatic_runway


def check_path(p):
    # Reject symlinks and Windows reparse points, including existing ancestors.
    for part in (p, *p.parents):
        try: s=part.lstat()
        except FileNotFoundError: continue
        if stat.S_ISLNK(s.st_mode) or getattr(s,'st_file_attributes',0)&0x400:
            raise ValueError('拒绝符号链接/重解析目录: '+str(part))
    return p


MARKER='.scsp-music-download-root'
MARKER_TEXT='SCSP Music Player independent raw resources v1\n'

def marked(root):
    p=check_path(root/MARKER)
    return p.is_file() and p.stat().st_size<256 and p.read_text(encoding='utf-8')==MARKER_TEXT

def root_path(dest, game):
    dest=check_path(Path(os.path.abspath(dest)))
    if dest == dest.parent: raise ValueError('请选择专用子目录，不使用磁盘根目录')
    owned=marked(dest)
    protected=[Path.home()/'AppData/LocalLow/BNE/imasscprism']
    if game and str(game).strip():
        current=Path(game).resolve()
        if not (owned and current==dest): protected.append(current)
    for g in protected:
        g=g.resolve()
        if dest==g or dest.is_relative_to(g) or g.is_relative_to(dest):
            raise ValueError('下载目录不得与游戏数据目录重叠')
    if dest.exists() and (not dest.is_dir() or (not owned and any(dest.iterdir()))):
        raise ValueError('请选择空目录、新目录或本播放器创建的独立下载目录')
    return dest


def entry_check(e):
    if not isinstance(e.get('file'),str) or not KEY.fullmatch(e['file']) or core.real_name(e)!=e['file']:
        raise ValueError('索引文件名校验失败: '+str(e.get('name')))
    if type(e['size']) is not int or not 0<e['size']<=core.MAX_FILE: raise ValueError('资源大小超限')
    if e.get('sha256') and not re.fullmatch(r'[0-9a-fA-F]{64}',e['sha256']): raise ValueError('无效 SHA-256')
    if e.get('resource_type') not in (0,1,64): raise ValueError('不支持的资源类型: '+str(e.get('resource_type')))
    return e


def dest_path(root,e):
    key=e['file']; return check_path(root/'D'/key[:2]/key)


def valid_header(e,head):
    head=head[4:] if e['resource_type']==1 else head
    signatures={'acb':(b'@UTF',),'awb':(b'AFS2',),'png':(b'UnityFS\0',b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff')}
    if not head.startswith(signatures[e['type']]): raise ValueError('资源头不符合预期类型')


def valid_content(e,data):
    if len(data)!=e['size']: raise ValueError('文件大小不符')
    if e.get('sha256') and hashlib.sha256(data).hexdigest()!=e['sha256'].lower(): raise ValueError('SHA-256 不符')
    valid_header(e,data[:16])


def state(root,e):
    p=dest_path(root,e)
    if not p.exists(): return 'missing'
    if not p.is_file() or p.stat().st_size!=e['size']: return 'conflict'
    try:
        with p.open('rb') as f:
            head=f.read(16); valid_header(e,head)
            if e.get('sha256'):
                h=hashlib.sha256(head)
                for chunk in iter(lambda:f.read(128*1024),b''):h.update(chunk)
                if h.hexdigest()!=e['sha256'].lower():return 'conflict'
    except (ValueError,OSError): return 'conflict'
    return 'existing'


def plan(index,root,code='',one=False,progress=lambda s:None,local=None,categories=('audio','cover'),runway=None):
    if index.get('schema')!=1 or not all(version(index)) or not isinstance(index.get('entries'),list): raise ValueError('索引版本/结构无效')
    categories=set(categories)
    if not categories or not categories <= {'audio','cover','instrumental','bgm','runway'}: raise ValueError('请选择有效下载类型')
    runway_rows={}; runway_issues=[]
    if 'runway' in categories or {'bgm','cover'} <= categories:
        if runway is not None and 'runway' in categories: runway_rows=validated_runway(index,runway)
        else: runway_rows,runway_issues=automatic_runway(index)
        if 'runway' not in categories: runway_issues=[r for r in runway_issues if r['code']=='bgm_shinyrunway2025']
    def category_for(e): return bank_category(e) or 'runway'
    banks=defaultdict(list); by_name=defaultdict(list); covers=defaultdict(list)
    for e in index['entries']:
        kind=e['type']; name=e['name'].casefold()
        if kind in ('acb','awb'):
            by_name[name].append(e); stem=PurePosixPath(name).stem
            if bank_category(e) or (stem in runway_rows and kind=='acb' and e==runway_rows[stem][1]): banks[stem].append(e)
        elif kind=='png':
            for n,_ in cover_keys(e): covers[n].append(e)
    groups=[]; issues=list(runway_issues); seen={}; statuses={}
    for c,items in sorted(banks.items(),key=lambda item: ({'audio':0,'instrumental':1,'bgm':2,'runway':3}[category_for(item[1][0])],item[0])):
        category=category_for(items[0])
        # Cover-only plans retain main-song groups; companion arrangements reuse jackets.
        if category not in categories and not (category=='audio' and 'cover' in categories): continue
        if code and c!=code.casefold(): continue
        primary=[e for e in items if e['type']=='acb'] or [e for e in items if e['type']=='awb']
        try:
            if len(primary)!=1: raise ValueError('主音频歧义')
            e=primary[0]; selected=[e]
            if e['type']=='acb':
                side=by_name[e['name'][:-4].casefold()+'.awb']
                if len(side)>1: raise ValueError('AWB 歧义')
                selected+=side
            if 'cover' in categories and category!='bgm':
                jacket=[runway_rows[c][2]] if category=='runway' else covers[int(parent_code(c)[:3])]
                if len(jacket)!=1: raise ValueError('封面缺失或歧义')
                selected+=jacket
            if category=='bgm' and c in runway_rows and 'cover' in categories: selected.append(runway_rows[c][2])
            selected=[e for e in selected if ('cover' if e['type']=='png' else category) in categories]
            for e in selected: entry_check(e)
            entries=[]
            for e in selected:
                k=e['file']; s=statuses.get(k)
                if s is None:
                    s=state(root,e)
                    if s=='missing' and local is not None and state(local,e)=='existing': s='local'
                    statuses[k]=s
                entries.append(dict(entry=e,state=s))
            if entries: groups.append(dict(code=c,category=category,files=entries))
        except (ValueError,KeyError,TypeError,OverflowError) as ex: issues.append(dict(code=c,error=str(ex)))
    if code and not groups: raise ValueError('未找到可完整规划的歌曲: '+code+'；'+str(issues[:2]))
    if one:
        groups=next(([g] for g in groups if any(r['state']=='missing' for r in g['files']) and all(r['state']!='conflict' for r in g['files'])),next(([g] for g in groups if any(r['state']=='conflict' for r in g['files'])),[]))
    for g in groups:
        for r in g['files']:
            e=r['entry']; k=e['file']
            if k in seen and seen[k]['entry']!=e: raise ValueError('同一文件键存在冲突元数据')
            seen[k]=r
    rows=list(seen.values()); counts=Counter(r['state'] for r in rows)
    return dict(game_version=index['game_version'],resource_version=index['resource_version'],songs=len(groups),files=len(rows),missing=counts['missing'],existing=counts['existing']+counts['local'],local_existing=counts['local'],conflict=counts['conflict'],bytes=sum(r['entry']['size'] for r in rows if r['state']=='missing'),total_bytes=sum(r['entry']['size'] for r in rows),sha256=sum(bool(r['entry'].get('sha256')) for r in rows),category_groups=dict(Counter(g['category'] for g in groups)),issues=issues,groups=groups,rows=rows)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None


def fetch(e,progress):
    key=e['file']; url=f'{core.CDN}/{key[:2]}/{key}'
    opener=urllib.request.build_opener(NoRedirect())
    for attempt in range(3):
        try:
            with opener.open(url,timeout=20) as r:
                data=r.read(e['size']+1)
            valid_content(e,data)
            return data
        except urllib.error.HTTPError as ex:
            code=ex.code; ex.close()
            if code not in (408,429,500,502,503,504) or attempt==2: raise ValueError(f'HTTP {code}，停止该资源') from ex
            delay=ex.headers.get('Retry-After','') if ex.headers else ''
            wait=min(30,int(delay)) if delay.isdigit() else 2**attempt
        except (OSError,http.client.HTTPException) as ex:
            if attempt==2: raise
            wait=2**attempt
        progress(f'网络重试 {attempt+1}/2: {e["name"]}');time.sleep(wait)


def publish(root,e,data):
    valid_content(e,data)
    p=dest_path(root,e);p.parent.mkdir(parents=True,exist_ok=True);check_path(p)
    tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.part')
    try:
        with tmp.open('xb') as f: f.write(data);f.flush();os.fsync(f.fileno())
        check_path(p)
        # Windows rename fails if destination exists; POSIX link is no-clobber.
        if os.name=='nt': os.rename(tmp,p)
        else: os.link(tmp,p)
    finally:
        if tmp.exists(): tmp.unlink()


# Streaming pattern adapted from Gakumas Music Player V0.1.4.3-dev
# engine/gakumas_download.py (GPL-3.0); SCSP URL/signatures/SHA-256 retained.
class Cancelled(Exception): pass

class FileCancellation:
    def __init__(self,path):self.path=Path(path) if path else None
    def is_set(self):return self.path is not None and self.path.exists()
    def wait(self,seconds):
        end=time.monotonic()+seconds
        while not self.is_set() and time.monotonic()<end:time.sleep(min(.1,max(0,end-time.monotonic())))
        return self.is_set()

def check_cancel(cancel):
    if cancel.is_set():raise Cancelled('下载已取消')


def stream_publish(root,e,opener,on_chunk,on_retry,cancel,header_check=valid_header):
    p=dest_path(root,e);p.parent.mkdir(parents=True,exist_ok=True);check_path(p)
    url=f'{core.CDN}/{e["file"][:2]}/{e["file"]}'
    for attempt in range(3):
        check_cancel(cancel)
        if hasattr(cancel,"before_request"):cancel.before_request()
        tmp=p.with_name(p.name+'.'+uuid.uuid4().hex+'.part')
        try:
            n=0;head=bytearray();h=hashlib.sha256() if e.get('sha256') else None
            with opener.open(url,timeout=20) as response:
                if response.getcode()!=200:raise ValueError('服务器未返回完整文件')
                with tmp.open('xb') as f:
                    while True:
                        check_cancel(cancel)
                        chunk=getattr(response,'read1',response.read)(128*1024)
                        if not chunk:break
                        n+=len(chunk);on_chunk(n,len(chunk))
                        if n>e['size']:raise ValueError('文件大小超过索引记录')
                        if len(head)<16:head.extend(chunk[:16-len(head)])
                        f.write(chunk)
                        if h is not None:h.update(chunk)
                    if n!=e['size']:raise ValueError('文件大小不符')
                    header_check(e,head)
                    if h is not None and h.hexdigest()!=e['sha256'].lower():raise ValueError('SHA-256 不符')
                    # Close flushes Python buffers. No per-file fsync; not a power-loss durability guarantee.
            check_cancel(cancel);check_path(p)
            if os.name=='nt':os.rename(tmp,p)
            else:os.link(tmp,p)
            return
        except urllib.error.HTTPError as ex:
            code=ex.code;delay=ex.headers.get('Retry-After','') if ex.headers else '';ex.close()
            if code not in (408,429,500,502,503,504) or attempt==2:raise ValueError(f'HTTP {code}，停止该资源') from ex
            # Do not shorten a server-requested delay; stop rather than retry after a long wait.
            if delay and (not delay.isdigit() or int(delay)>30):raise ValueError(f'HTTP {code}：服务器要求稍后重试') from ex
            wait=int(delay) if delay.isdigit() else 2**attempt
            if code==429:wait=max(2,wait)
            if hasattr(cancel,'defer') and (code==429 or delay):cancel.defer(wait)
        except (OSError,http.client.HTTPException) as ex:
            if attempt==2 or isinstance(ex,FileExistsError):raise
            wait=2**attempt
        finally:
            tmp.unlink(missing_ok=True)
        on_retry(f'网络重试 {attempt+1}/2: {e["name"]}')
        if cancel.wait(wait):raise Cancelled('下载已取消')


class TaskControl:
    """Shared cooldown and stop signal. Existing requests may finish a read before stopping."""
    def __init__(self, external):
        self.external=external; self.stop=threading.Event(); self.lock=threading.Lock(); self.until=0.0
    def is_set(self):return self.stop.is_set() or self.external.is_set()
    def wait(self,seconds):
        end=time.monotonic()+seconds
        while not self.is_set() and time.monotonic()<end:self.stop.wait(min(.1,max(0,end-time.monotonic())))
        return self.is_set()
    def defer(self,seconds):
        with self.lock:self.until=max(self.until,time.monotonic()+seconds)
    def before_request(self):
        while True:
            check_cancel(self)
            with self.lock:delay=self.until-time.monotonic()
            if delay<=0:return
            if self.wait(delay):raise Cancelled('下载已停止')

class DownloadStats:
    def __init__(self,p,progress):
        self.total=p['bytes'];self.files=p['missing'];self.progress=progress;self.lock=threading.RLock()
        self.start=time.monotonic();self.last=self.start-1;self.samples=deque([(self.start,0)])
        self.network=self.complete=self.done=self.late=0;self.partial={};self.active={};self.details=[]
    def emit(self,name,partial=None,received=0,force=False,key=None):
        with self.lock:
            now=time.monotonic();self.network+=received
            if partial is not None:self.partial[key or name]=partial
            if not force and now-self.last<.2:return
            self.last=now;self.samples.append((now,self.network))
            while len(self.samples)>2 and now-self.samples[1][0]>=3:self.samples.popleft()
            then,count=self.samples[0];elapsed=max(0,now-self.start)
            speed=(self.network-count)/max(.001,now-then);average=self.network/max(.001,elapsed)
            current=min(self.total,self.complete+sum(self.partial.values()));remaining=max(0,self.total-current)
            self.progress('DOWNLOAD '+json.dumps(dict(done=self.done,late=self.late,files=self.files,bytes=current,verified=self.complete,total=self.total,network=self.network,speed=speed,average=average,elapsed=elapsed,eta=remaining/speed if speed>0 else None,name=name,active=len(self.active)),ensure_ascii=False))
    def begin(self,e):
        with self.lock:
            self.active[e['file']]=e['name'];self.emit(e['name'])
    def chunk(self,e,n,b):self.emit(e['name'],n,b,key=e['file'])
    def retry(self,e,message):
        with self.lock:
            self.partial.pop(e['file'],None);self.emit(e['name'],force=True);self.progress(message)
    def finish(self,e,status,planned_missing,error=None):
        with self.lock:
            self.active.pop(e['file'],None);self.partial.pop(e['file'],None)
            if status=='downloaded':self.done+=1;self.complete+=e['size']
            if status=='skipped' and planned_missing:self.late+=1;self.complete+=e['size']
            row=dict(name=e['name'],file=e['file'],size=e['size'],status=status)
            if error is not None:row['error']=error
            self.details.append(row);self.progress('FILE '+json.dumps(row,ensure_ascii=False));self.emit(e['name'])
    def heartbeat(self):
        with self.lock:
            name=next(iter(self.active.values()),'等待任务')
            self.emit(name,force=True)


def execute(p,root,progress,fetcher=None,local=None,cancel=None,workers=1,*,state_check=state,header_check=valid_header):
    if workers not in (1,2,4):raise ValueError('并发数仅支持 1、2、4')
    external=cancel or threading.Event();control=TaskControl(external);check_cancel(control)
    if p['conflict']: raise ValueError('下载目录存在冲突文件，未启动下载；请检查或换一个目录')
    if not p['missing']: return dict(downloaded=0,skipped=p['existing'],failed=0,errors=[],remaining=0,results=[])
    root.mkdir(parents=True,exist_ok=True);check_path(root)
    if shutil.disk_usage(root).free<p['bytes']: raise ValueError('下载目录磁盘剩余空间不足')
    if not marked(root):
        if any(root.iterdir()): raise ValueError('下载目录不再为空，请重新规划')
        with (root/MARKER).open('x',encoding='utf-8',newline='\n') as f: f.write(MARKER_TEXT)
    stats=DownloadStats(p,progress);stats.emit('准备下载',force=True)
    queue=iter(enumerate(p['rows'],1));queue_lock=threading.Lock();errors=[];skipped=0;verified_bytes=0
    def worker():
        nonlocal skipped,verified_bytes
        opener=None
        try:
            if fetcher is None:opener=create_transport(core.CDN)
            while not control.is_set():
                control.before_request()
                with queue_lock:
                    if control.is_set():return
                    item=next(queue,None)
                if item is None:return
                i,r=item;e=r['entry'];missing=r['state']=='missing'
                try:
                    check_cancel(control)
                    s=state_check(root,e)
                    if s=='existing' or (s=='missing' and local is not None and state_check(local,e)=='existing'):
                        with stats.lock:skipped+=1
                        stats.finish(e,'skipped',missing)
                    else:
                        if s=='conflict':raise ValueError('已有文件不符，拒绝覆盖')
                        if not missing:raise ValueError('预览后文件状态变化，请重新规划')
                        stats.begin(e)
                        if fetcher is None:stream_publish(root,e,opener,lambda n,b:stats.chunk(e,n,b),lambda msg:stats.retry(e,msg),control,header_check=header_check)
                        else:
                            data=fetcher(e,progress);check_cancel(control);publish(root,e,data);stats.chunk(e,len(data),len(data))
                        stats.finish(e,'downloaded',missing)
                    with stats.lock:
                        verified_bytes+=e['size']
                        if fetcher is not None:progress(f'PROGRESS {i} {p["files"]} {verified_bytes} {p["total_bytes"]} {e["name"]}')
                except Cancelled:
                    stats.finish(e,'cancelled',missing);return
                except Exception as ex:
                    control.stop.set()
                    with stats.lock:errors.append(dict(name=e['name'],error=str(ex)));stats.finish(e,'failed',missing,str(ex));progress('失败，停止后续下载: '+e['name']+' | '+str(ex))
                    return
        except Cancelled:return
        except Exception as ex:
            control.stop.set()
            with stats.lock:progress('下载工作线程失败: '+str(ex));errors.append(dict(name='',error=str(ex)))
        finally:
            if opener is not None:opener.close()
    # Legacy injected fetchers remain serial; production uses bounded independent workers.
    count=1 if fetcher is not None else min(workers,p['missing'])
    with ThreadPoolExecutor(max_workers=count,thread_name_prefix='scsp-download') as pool:
        futures=[pool.submit(worker) for _ in range(count)]
        while True:
            _,pending=wait(futures,timeout=.25)
            if not pending:break
            stats.heartbeat()
        for future in futures:future.result()
    stats.emit('任务结束',force=True)
    if external.is_set():raise Cancelled('下载已取消')
    failed=sum(x['status']=='failed' for x in stats.details)
    return dict(downloaded=stats.done,skipped=skipped,failed=failed,errors=errors,remaining=p['files']-stats.done-skipped-failed,results=stats.details)


def main():
    a=argparse.ArgumentParser();a.add_argument('command',choices=['plan','download']);a.add_argument('--index',required=True);a.add_argument('--dest',required=True);a.add_argument('--game-root',default='');a.add_argument('--code',default='');a.add_argument('--one',action='store_true');a.add_argument('--expected',default='');a.add_argument('--cancel-file',default='');a.add_argument('--local',default='');a.add_argument('--workers',type=int,choices=(1,2,4),default=1);a.add_argument('--categories',nargs='+',choices=['audio','cover','instrumental','bgm','runway'],default=['audio','cover']);a.add_argument('--runway',default='');args=a.parse_args()
    cancel=FileCancellation(args.cancel_file)
    root=root_path(args.dest,args.game_root);index=read_json(args.index)
    local=check_path(Path(os.path.abspath(args.local))) if args.local.strip() else None
    if local is not None:
        if not (local/'D').is_dir(): raise ValueError('游戏目录必须包含 D 子目录')
        if local==root or root.is_relative_to(local) or local.is_relative_to(root): raise ValueError('独立目录与游戏目录不得重叠')
    progress=lambda s:print(s,file=sys.stderr,flush=True)
    p=plan(index,root,args.code,args.one,progress,local,args.categories,read_json(args.runway) if args.runway and 'runway' in args.categories else None)
    # Bind confirmation to exact scope, version, file metadata and states, not only byte count.
    fingerprint=hashlib.sha256(json.dumps(dict(root=str(root),local=str(local),categories=sorted(args.categories),workers=args.workers,plan=p),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    if args.command=='plan':
        result={k:v for k,v in p.items() if k not in ('groups','rows')};result['fingerprint']=fingerprint;result['codes']=[g['code'] for g in p['groups']]
        result['resources']=[dict(name=r['entry']['name'],file=r['entry']['file'],size=r['entry']['size'],state=r['state']) for r in p['rows']]
        breakdown={k:dict(total=0,pending=0,skip=0,conflict=0,pending_bytes=0) for k in args.categories}
        file_categories={r['entry']['file']:('cover' if r['entry']['type']=='png' else g['category']) for g in p['groups'] for r in g['files']}
        for row in p['rows']:
            e=row['entry'];k=file_categories[e['file']]
            if k not in breakdown:continue
            b=breakdown[k];b['total']+=1
            if row['state']=='missing':b['pending']+=1;b['pending_bytes']+=e['size']
            elif row['state']=='conflict':b['conflict']+=1
            else:b['skip']+=1
        result['category_files']=breakdown
    else:
        if not args.expected or args.expected!=fingerprint: raise ValueError('下载计划已变化，请重新预览确认')
        result=execute(p,root,progress,local=local,cancel=cancel,workers=args.workers)
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':
    try: main()
    except Exception as e: print(str(e),file=sys.stderr,flush=True);sys.exit(1)
