"""Index-only UI candidate research; bounded UnityFS directory/string inspection.
No Master Data requirement, no runtime claim, no automatic cover assignment.
"""
import argparse, csv, hashlib, json, re, struct, threading, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import target_download as td
from bgm_candidates import validate, header, state
from music_index import read_json, payload

VERSION='0.4.2.7.2.1-dev'
LIMIT=128*1024*1024
UI=re.compile(r'^(?:music(?:selection|basicinfo|infooverlay|rankingoverlay|rateoverlay|addtofavorite|masterdifficulty|clearstatus)|livemusic(?:selection|typeandattribute|difficultyselector|reward)|runwaybgmsetting|soundview|livesettingpopupsoundtab|bgm(?:selection|setting|view)|jukebox|soundtrack)')
VISUAL=re.compile(r'(?:jacket|no_?image|no_?cover|music_?cover|music_?default|music_?type|ico_bgm|bgm_?(?:cover|jacket|icon)|soundtrack|jukebox)')
CLUE=re.compile(rb'(?:jacket|no_?image|no_?cover|musicselection|bgm|rawimage|spriteatlas|texture2d|runwaybgm|songname|songtype|music_jacket|soundview)',re.I)

def sha(b):return hashlib.sha256(b).hexdigest()
def basename(n):return n.rsplit('/',1)[-1].casefold()
def visual(n):
    n=basename(n)
    return not re.fullmatch(r'music_jacket_\d+\.png',n) and bool(VISUAL.search(n))
def priority(row):
    e=row['entry'];return ({'prefab':0,'spriteatlas':1,'png':2}[e['type']],e['name'])

def preflight():
    import lz4.block
    from PIL import Image
    # Exercise native LZ4 and Pillow before any network operation.
    if lz4.block.decompress(lz4.block.compress(b'SCSP'))!=b'SCSP':raise RuntimeError('LZ4 自检失败')
    if Image.new('RGBA',(1,1)).size!=(1,1):raise RuntimeError('Pillow 自检失败')
    from unity_texture_research import preview
    o=dict(values={'m_Width':4,'m_Height':4,'m_TextureFormat':25,'m_MipCount':1,'m_StreamData.path':'test.resS','m_StreamData.offset':0,'m_StreamData.size':16})
    if preview(o,[({'name':'test.resS'},bytes([64])+b'\0'*15)])[0].size!=(4,4):raise RuntimeError('BC7 自检失败')

def history_roots(base):
    base=Path(base)
    if not base.is_dir():return []
    return [p/'samples' for p in sorted(base.iterdir(),reverse=True) if p.is_dir() and not p.is_symlink() and (p/'samples'/'D').is_dir()][:100]

def plan(index):
    if index.get('schema')!=1 or not index.get('resource_version') or not index.get('game_version'):raise ValueError('索引结构不符')
    entries=index['entries'];byname=defaultdict(list);chosen={};edges=[];unresolved=[]
    for e in entries:byname[e['name'].casefold()].append(e)
    def add(e,reason):
        validate(e)
        if e['file'] in chosen and chosen[e['file']]['entry']!=e:raise ValueError('资源标识冲突')
        r=chosen.setdefault(e['file'],dict(entry=e,reasons=[]))
        if reason not in r['reasons']:r['reasons'].append(reason)
    roots=[e for e in entries if e['resource_type']==1 and ((e['type']=='prefab' and UI.search(basename(e['name']))) or (e['type']=='spriteatlas' and basename(e['name']) in ('musicselection.spriteatlas','ui.spriteatlas','baseatlas.spriteatlas')))]
    for e in roots:
        add(e,'UI root / atlas')
        for d in e.get('dependencies',[]):
            if not (d.endswith('.spriteatlas') or (d.endswith('.png') and visual(d)) or (d.endswith('.prefab') and UI.search(basename(d)))):continue
            matches=[v for v in byname[d.casefold()] if v['resource_type']==1 and v['type'] in ('png','spriteatlas','prefab')]
            if len(matches)!=1:unresolved.append(dict(source=e['name'],dependency=d,matches=len(matches)));continue
            a=matches[0];add(a,'direct UI dependency');edges.append(dict(source=e['name'],target=a['name'],target_file=a['file']))
    for e in entries:
        if e['resource_type']==1 and e['type']=='png' and visual(e['name']):add(e,'visual name candidate')
    rows=sorted(chosen.values(),key=priority)
    if not rows or len(rows)>250 or sum(r['entry']['size'] for r in rows)>96*1024*1024:raise ValueError('候选计划超限（250项/96MiB）；请先审查规则')
    return dict(schema=1,version=VERSION,game_version=index['game_version'],resource_version=index['resource_version'],index_entries=len(entries),atlas_inventory=[dict(name=e['name'],file=e['file'],size=e['size'],contents=e.get('contents',[]),content_addresses=e.get('content_addresses',[])) for e in entries if e['type']=='spriteatlas'],rows=rows,edges=edges,unresolved_dependencies=unresolved,summary=dict(ui_roots=len(roots),candidates=len(rows),bytes=sum(r['entry']['size'] for r in rows),types=dict(Counter(r['entry']['type'] for r in rows)),dependency_edges=len(edges),unresolved=len(unresolved)),research_only=True,auto_apply=False)

def unityfs(data):
    """Strict size-bounded UnityFS v6–8 metadata/blocks; not a SerializedFile parser."""
    import lz4.block
    if not data.startswith(b'UnityFS\0') or len(data)>LIMIT:raise ValueError('非受支持 UnityFS 或超限')
    pos=8
    def u(fmt):
        nonlocal pos
        n=struct.calcsize(fmt)
        if pos+n>len(data):raise ValueError('UnityFS header truncated')
        v=struct.unpack_from(fmt,data,pos);pos+=n;return v
    def cstr(b,p):
        end=b.find(b'\0',p,min(len(b),p+4096))
        if end<0:raise ValueError('unterminated string')
        return b[p:end].decode('utf-8'),end+1
    (version,)=u('>I');player,pos=cstr(data,pos);engine,pos=cstr(data,pos)
    total,csize,usize,flags=u('>QIII')
    if version not in (6,7,8) or total!=len(data) or not 0<csize<=len(data) or not 0<usize<=LIMIT:raise ValueError('UnityFS header mismatch')
    if version>=7:pos=(pos+15)&~15
    def dec(b,n,mode):
        if n>LIMIT:raise ValueError('UnityFS expansion limit')
        if mode==0:out=b
        elif mode in (2,3):out=lz4.block.decompress(b,uncompressed_size=n)
        else:raise ValueError('unsupported UnityFS compression '+str(mode))
        if len(out)!=n:raise ValueError('UnityFS decompressed length mismatch')
        return out
    info_start=len(data)-csize if flags&0x80 else pos
    if info_start<pos or info_start+csize>len(data):raise ValueError('UnityFS info bounds')
    info=dec(data[info_start:info_start+csize],usize,flags&63)
    p=16
    def read(fmt):
        nonlocal p
        n=struct.calcsize(fmt)
        if p+n>len(info):raise ValueError('UnityFS info truncated')
        v=struct.unpack_from(fmt,info,p);p+=n;return v
    (count,)=read('>I')
    if count>100000:raise ValueError('too many blocks')
    blocks=[read('>IIH') for _ in range(count)]
    (count,)=read('>I')
    if count>10000:raise ValueError('too many nodes')
    nodes=[]
    for _ in range(count):
        off,size,fl=read('>QQI');name,p=cstr(info,p);nodes.append(dict(name=name,offset=off,size=size,flags=fl))
    if p!=len(info) or sum(v[0] for v in blocks)>LIMIT:raise ValueError('UnityFS info or expansion mismatch')
    start=pos if flags&0x80 else info_start+csize
    if flags&0x200:start=(start+15)&~15
    end=info_start if flags&0x80 else len(data)
    pieces=[]
    for size,compressed,fl in blocks:
        if start+compressed>end:raise ValueError('UnityFS block bounds')
        pieces.append(dec(data[start:start+compressed],size,fl&63));start+=compressed
    if start!=end:raise ValueError('UnityFS trailing bytes')
    raw=b''.join(pieces);result=[]
    for n in nodes:
        if n['offset']+n['size']>len(raw):raise ValueError('UnityFS node bounds')
        b=raw[n['offset']:n['offset']+n['size']];n.update(sha256=sha(b));result.append((n,b))
    return dict(format=version,engine=engine,flags=flags,blocks=len(blocks),expanded_bytes=len(raw)),result

def inspect_bundle(data):
    meta,nodes=unityfs(data);rows=[]
    for node,b in nodes:
        hits=[]
        # resS is bulk texture/audio data, not useful for field names.
        if not node['name'].lower().endswith(('.ress','.resource')):
            for m in re.finditer(rb'[\x20-\x7e]{4,240}',b):
                if CLUE.search(m.group()):
                    hits.append(dict(offset=m.start(),text=m.group().decode('ascii')))
                    if len(hits)>=5000:break
        rows.append(dict(**node,string_clues=hits,clues_capped=len(hits)==5000))
    return dict(**meta,nodes=rows,scope='UnityFS nodes and printable byte strings only; not object references or runtime bindings')

def scan(p,roots,out,legacy=None,progress=lambda _:None):
    preflight()
    out=Path(out);out.mkdir(parents=True,exist_ok=False);bundles=out/'bundles';bundles.mkdir();records=[]
    objects_dir=out/'objects';objects_dir.mkdir();previews=out/'previews';previews.mkdir()
    z=zipfile.ZipFile(legacy) if legacy else None
    try:
        zm=defaultdict(list)
        if z:
            for info in z.infolist():
                name=Path(info.filename).name
                if re.fullmatch(r'[A-Z2-7]{26}_.+\.bundle',name):zm[name[:26]].append(info)
        for row in p['rows']:
            e=row['entry'];k=e['file'];r=dict(name=e['name'],file=k,status='missing',auto_apply=False,errors=[]);records.append(r);data=None
            for root in roots:
                try:
                    f=td.dest_path(Path(root),e)
                    if state(Path(root),e)!='existing':continue
                    data=payload(f,e);r.update(source='current_raw_index_size_header_validated',raw_sha256=sha(f.read_bytes()));break
                except Exception as ex:r['errors'].append(str(ex))
            if data is None and z and len(zm[k])==1:
                info=zm[k][0]
                if info.file_size==e['size']-4 and info.file_size<=LIMIT:
                    data=z.read(info);r['source']='historical_decoded_bundle_key_size_only_not_current_raw_verified'
            if data is None:continue
            try:
                r['payload_sha256']=sha(data);r['inspection']=inspect_bundle(data);r['status']='inspected'
                (bundles/(k+'.bundle')).write_bytes(data)
                r['objects']=inspect_objects(data,k,objects_dir,previews)
            except Exception as ex:r['status']='unsupported_bundle';r['errors'].append(str(ex))
            progress(f"{r['status']} {e['name']}")
    finally:
        if z:z.close()
    result=dict(**p,records=records,observations=dict(Counter(r['status'] for r in records)),confirmed_ordinary_bgm_covers=0)
    result['object_summary']=dict(objects=sum(r.get('objects',{}).get('objects',0) for r in records),parsed=sum(r.get('objects',{}).get('parsed',0) for r in records),textures=sum(r.get('objects',{}).get('textures',0) for r in records),previews=sum(r.get('objects',{}).get('previews',0) for r in records))
    links=resolve_external(objects_dir);result['cross_bundle_reference_summary']=links['counts']
    (out/'cross_bundle_references.json').write_text(json.dumps(links,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'public_cover_report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (out/'candidate_plan.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['name','file','size','status','source','reasons'])
        for row,r in zip(p['rows'],records):w.writerow([r['name'],r['file'],row['entry']['size'],r['status'],r.get('source',''),'; '.join(row['reasons'])])
    return result

def resolve_external(objects_dir):
    """Match only exact CAB node name and PathID across already inspected bundles."""
    nodes=defaultdict(list);documents=[];links=[]
    for f in sorted(Path(objects_dir).glob('*.json')):
        for node in json.loads(f.read_text(encoding='utf-8')):
            records={o['path_id']:o for o in node['objects']};nodes[node['node']].append((f.stem,records));documents.append((f.stem,node))
    for source,node in documents:
        for o in node['objects']:
            for ref in o.get('references',[]):
                if ref['resolution']!='external_file':continue
                name=ref['external_path'].rsplit('/',1)[-1];targets=nodes.get(name,[]);row=dict(source_bundle=source,source_node=node['node'],source_path_id=o['path_id'],field=ref['field'],external_path=ref['external_path'],target_path_id=ref['path_id'])
                if len(targets)!=1:row['status']='missing_bundle' if not targets else 'ambiguous_bundle'
                else:
                    key,records=targets[0];target=records.get(ref['path_id']);row['status']='resolved' if target else 'missing_path_id'
                    if target:row.update(target_bundle=key,target_class=target['class_id'],target_name=target.get('name'))
                links.append(row)
    return dict(counts=dict(Counter(x['status'] for x in links)),references=links,scope='exact serialized CAB basename and PathID; not runtime binding')

def inspect_objects(data,key,objects_dir,previews):
    from unity_object_research import inspect
    from unity_texture_research import preview
    _,nodes=unityfs(data);files=[];summary=dict(objects=0,parsed=0,textures=0,previews=0,errors=[])
    for node,b in nodes:
        if node['name'].lower().endswith(('.ress','.resource')):continue
        try:obj=inspect(b)
        except Exception as ex:summary['errors'].append(dict(node=node['name'],error=str(ex)));continue
        summary['objects']+=len(obj['objects']);summary['parsed']+=obj['status_counts'].get('parsed_exact_size',0)
        for item in obj['objects']:
            if item['class_id']!=28:continue
            summary['textures']+=1
            try:
                im,digest=preview(item,nodes)
                filename=key+'_'+str(len(files))+'_'+item['path_id']+'.png'
                im.save(previews/filename);item['preview']=dict(file=filename,stream_sha256=digest,rgba_sha256=sha(im.tobytes()),width=im.width,height=im.height);summary['previews']+=1
            except Exception as ex:item['preview_error']=str(ex)
        files.append(dict(node=node['name'],**obj))
    (objects_dir/(key+'.json')).write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return summary

def acquire(p,dest,roots,progress,cancel,*,execute=td.execute):
    """Independent research queue; reuse unchanged transport, isolate size failures.
    Stop on HTTP, other network failures or cancellation; do not override cooldown.
    """
    preflight();dest=td.root_path(dest,None);roots=[Path(r).resolve() for r in roots]
    if any(dest==r or dest.is_relative_to(r) or r.is_relative_to(dest) for r in roots):raise ValueError('研究目录与原资源根重叠')
    def combined(root,e):
        s=state(root,e)
        return 'existing' if s=='missing' and any(state(r,e)=='existing' for r in roots) else s
    rows=sorted(p['rows'],key=priority);results=[];stop_reason=None
    for row in rows:
        if cancel.is_set():stop_reason='cancelled';break
        e=row['entry'];s=combined(dest,e)
        if s=='existing':results.append(dict(name=e['name'],file=e['file'],status='skipped'));continue
        if s=='conflict':results.append(dict(name=e['name'],file=e['file'],status='failed',error='已有文件冲突，拒绝覆盖'));continue
        q=dict(rows=[dict(entry=e,state='missing')],files=1,missing=1,existing=0,conflict=0,bytes=e['size'],total_bytes=e['size'])
        try:r=execute(q,dest,progress,cancel=cancel,workers=1,state_check=combined,header_check=header)
        except td.Cancelled:stop_reason='cancelled';break
        details=r.get('results',[])
        if r.get('downloaded')==1:results.extend(details)
        elif r.get('skipped')==1:results.extend(details or [dict(name=e['name'],file=e['file'],status='skipped')])
        else:
            results.extend(details or [dict(name=e['name'],file=e['file'],status='failed',error=str(r.get('errors',[])))])
            errors=[x.get('error','') for x in r.get('errors',[])]
            # Only bounded per-file validation failures continue. Never ignore systemic network errors.
            if errors and all(x in ('文件大小不符','文件大小超过索引记录','SHA-256 不符','资源头不符合预期类型','候选资源不是 UnityFS') for x in errors):
                progress('单文件校验失败，继续下一研究资源: '+e['name']);continue
            stop_reason='network_or_other_failure';break
    counts=Counter(r['status'] for r in results)
    return dict(downloaded=counts['downloaded'],skipped=counts['skipped'],failed=counts['failed'],remaining=len(rows)-len(results),results=results,stop_reason=stop_reason)

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--index',required=True,type=Path);a.add_argument('--root',action='append',type=Path,default=[]);a.add_argument('--legacy-bundles',type=Path);a.add_argument('--output',required=True,type=Path);v=a.parse_args();p=plan(read_json(v.index));r=scan(p,v.root,v.output,v.legacy_bundles,print);print(r['summary'],r['observations'])
if __name__=='__main__':main()
