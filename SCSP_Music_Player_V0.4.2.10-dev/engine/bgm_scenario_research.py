"""GPL-3.0. Sample-derived scenario layout research, not official opcode semantics.
No player integration. Unknown layouts remain unsupported; no automatic cover assignment.
"""
import argparse, csv, hashlib, json, re, struct, threading, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import bgm_relation_research as rel
import target_download as td
from music_index import local_path, payload

MAX_DECODED = 16 * 1024 * 1024
VERSION = '0.4.2.7.2-dev'

def digest(data): return hashlib.sha256(data).hexdigest()

def fixed_text(raw):
    value, sep, padding = raw.partition(b'\0')
    if not sep or any(padding): raise ValueError('未知字符串槽布局')
    return value.decode('utf-8', errors='strict')

def fixed_encode(s, n):
    b=s.encode('utf-8')
    if len(b)>=n or b'\0' in b: raise ValueError('无效固定字符串')
    return b.ljust(n,b'\0')

def encode_chapter(o):
    return (struct.pack('<5I',*o['header'])+fixed_encode(o['chapter_id'],28)+
            b''.join(fixed_encode(v['value'],128) for v in o['strings_a']+o['audio_paths'])+
            b''.join(struct.pack('<5I',*v['words']) for v in o['commands']))

def parse_chapter(data, expected):
    if len(data)<48 or len(data)>MAX_DECODED: raise ValueError('章节长度超限或不足')
    h=list(struct.unpack_from('<5I',data)); _,a,b,c,_=h
    if h[0]!=1 or h[4]!=0 or 48+128*(a+b)+20*c!=len(data): raise ValueError('不符合已观察到的章节布局')
    chapter=fixed_text(data[20:48])
    if chapter.casefold()!=expected.casefold(): raise ValueError('章节内部身份与索引不同')
    def slot(i):
        p=48+i*128
        return dict(offset=p,value=fixed_text(data[p:p+128]))
    first=[slot(i) for i in range(a)]; audio=[slot(a+i) for i in range(b)]
    base=48+128*(a+b); commands=[dict(offset=base+i*20,words=list(struct.unpack_from('<5I',data,base+i*20))) for i in range(c)]
    for i,item in enumerate(audio):
        parts=item['value'].split('/')
        item.update(slot=i,reference_candidate=10000+i,kind=parts[0],bank=parts[1] if len(parts)==3 else None,cue=parts[2] if len(parts)==3 else None,reference_candidates=[])
    refs={v['reference_candidate']:v for v in audio}
    # Only the observed 45/word2 and 32/word1 and 43/word1 patterns are reported, not named as official operations.
    for cmd in commands:
        w=cmd['words']; field={45:2,32:1,43:1}.get(w[0])
        if field is not None and w[field] in refs:
            refs[w[field]]['reference_candidates'].append(dict(offset=cmd['offset'],opcode=w[0],word_index=field,words=w))
    result=dict(header=h,chapter_id=chapter,strings_a=first,audio_paths=audio,commands=commands)
    if encode_chapter(result)!=data:raise ValueError('章节重编码不一致')
    return result

def encode_deps(o):
    return (bytes([o['tag']])+struct.pack('<I',len(o['numeric_records']))+
            b''.join(bytes([v['tag']])+struct.pack('<4I',*v['words'])+struct.pack('<%dI'%len(v['extra_words']),*v['extra_words']) for v in o['numeric_records'])+
            struct.pack('<I',len(o['strings']))+b''.join(struct.pack('<iI',v['marker'],len(v['value'].encode('utf-8')))+v['value'].encode('utf-8') for v in o['strings'])+struct.pack('<I',o['tail']))

def parse_deps(data,expected):
    if len(data)<13 or len(data)>MAX_DECODED:raise ValueError('依赖表长度异常')
    p=0
    def take(n):
        nonlocal p
        if n<0 or n>len(data)-p:raise ValueError('依赖表截断或长度越界')
        out=data[p:p+n];p+=n;return out
    def u():return struct.unpack('<I',take(4))[0]
    tag=take(1)[0];n=u()
    if tag!=3 or n>len(data)//5:raise ValueError('未知依赖表头')
    nums=[]
    for _ in range(n):
        off=p;t=take(1)[0]
        if t!=4:raise ValueError('未知数值记录布局')
        words=list(struct.unpack('<4I',take(16))); count=words[3]
        if count>(len(data)-p)//4:raise ValueError('数值记录附加字段越界')
        extras=list(struct.unpack('<%dI'%count,take(4*count)))
        nums.append(dict(offset=off,tag=t,words=words,extra_words=extras))
    n=u(); strings=[]
    if n>len(data)//8:raise ValueError('字符串数量超限')
    for _ in range(n):
        off=p;marker=struct.unpack('<i',take(4))[0];size=u()
        if marker!=-size-1:raise ValueError('未知字符串长度标记')
        strings.append(dict(offset=off,marker=marker,value=take(size).decode('utf-8')))
    tail=u()
    if tail!=0 or p!=len(data) or sum(v['value'].casefold()==expected.casefold() for v in strings)!=1:raise ValueError('依赖表尾部或章节身份不符')
    o=dict(tag=tag,numeric_records=nums,strings=strings,tail=tail)
    if encode_deps(o)!=data:raise ValueError('依赖表重编码不一致')
    return o

def parse_text(data,expected):
    # Only a single terminal array comma is accepted, never general regex rewriting.
    text=data.decode('utf-8-sig'); repaired=False
    try: rows=json.loads(text)
    except json.JSONDecodeError:
        m=re.search(r',\s*\]\s*$',text)
        if not m:raise
        rows=json.loads(text[:m.start()]+text[m.start()+1:]);repaired=True
    if not isinstance(rows,list) or not all(isinstance(r,dict) and isinstance(r.get('key'),str) and isinstance(r.get('text'),str) for r in rows):raise ValueError('未知剧情文本结构')
    # Retain strict local identity for ordinary keys; recognize observed cross-chapter and bracket variants without changing original keys.
    foreign=[]; bracket=[]; local=0
    for r in rows:
        k=r['key'].casefold()
        if k.startswith('scenario_'+expected.casefold()+'_'):local+=1;continue
        m=re.fullmatch(r'scenario_(\[)?(s\d{2}_\d{8}_\d{2})_\d{4}(\])?',k)
        if not m or bool(m[1])!=bool(m[3]):raise ValueError('未知剧情文本 Key')
        if m[1]:bracket.append(r['key'])
        if m[2]!=expected.casefold():foreign.append(r['key'])
        else:local+=1
    if rows and not local:raise ValueError('无本章节文本身份')
    out=dict(record_count=len(rows),terminal_comma_removed_in_memory=repaired)
    if foreign:out['cross_chapter_keys']=foreign
    if bracket:out['bracket_keys']=bracket
    return out

def new_report(index_path, extractor_path):
    index,sha,manifest,names,master,loc,runway=rel.load_inputs(index_path,extractor_path)
    r=rel.build(index,names,master,loc,runway,rel.read_json(rel.OBS));r.update(index_sha256=sha,extractor_sha256=rel.sha(extractor_path),extractor_version=manifest['parserVersion'],observations_sha256=rel.sha(rel.OBS))
    return index,r

def select(report, scope):
    if scope not in ('priority','all'):raise ValueError('未知范围')
    ids=set(report['priority_ids'])
    return [c for c in report['payload_candidates'] if scope=='all' or c['entry']['id'] in ids]

def scan(report,index,roots,scope='all',progress=lambda _:None):
    byid={e['id']:e for e in index['entries']}; tracks=defaultdict(list); banks=defaultdict(list)
    for t in report['tracks']:
        k=t['bank'].casefold();banks[k].append(t)
        for a in set(v.casefold() for v in t['aliases']):tracks[k,a].append(t)
    records=[]; links=[]; dep_links=[]
    for candidate in select(report,scope):
        e=byid[candidate['entry']['id']]; rel.check_sample_entry(e)
        if rel.fingerprint(e)!=candidate['entry']:raise ValueError('资源指纹变化')
        r=dict(id=e['id'],file=e['file'],name=e['name'],kind=candidate['kind'],status='missing');records.append(r)
        errors=[]; data=None
        for root in roots:
            try:
                p=td.dest_path(root,e)
                if not p.exists():continue
                path=local_path(root,e)
                if path is None:raise ValueError('资源大小不匹配')
                data=payload(path,e);r.update(raw_sha256=rel.sha(path),decoded_sha256=digest(data),decoded_bytes=len(data),status='decoded');break
            except Exception as ex:errors.append(str(ex))
        if errors:r['local_errors']=errors
        if data is None:
            if errors:r['status']='decode_error'
            continue
        expected=candidate['scenario']+'_'+candidate['chapter']
        try:
            if len(data)>MAX_DECODED:raise ValueError('解码后尺寸超限')
            if candidate['kind']=='chapter' and e['type']=='bytes':
                o=parse_chapter(data,expected);r.update(status='chapter_parsed',structure=o,roundtrip=True)
                for v in o['audio_paths']:
                    if v['kind'].casefold()!='bgm' or not v['bank'] or not v['cue']:continue
                    found=tracks.get((v['bank'].casefold(),v['cue'].casefold()),[])
                    identities=[dict(bank=t['bank'],source=t['source'],source_file=t['source_file'],subsong=t['subsong']) for t in found]
                    links.append(dict(resource_id=e['id'],decoded_sha256=r['decoded_sha256'],path=v['value'],path_offset=v['offset'],references=v['reference_candidates'],track_candidates=identities,status='unique_historical_track' if len(found)==1 else 'ambiguous_historical_track' if found else 'unmatched_historical_track',auto_apply=False))
            elif candidate['kind']=='deps':
                o=parse_deps(data,expected);r.update(status='deps_parsed',structure=o,roundtrip=True)
                for v in o['strings']:
                    if v['value'].casefold() in banks:dep_links.append(dict(resource_id=e['id'],decoded_sha256=r['decoded_sha256'],bank=v['value'],offset=v['offset'],status='bank_dependency_only'))
            elif candidate['kind']=='chapter' and e['type']=='json':r.update(status='text_parsed',text_info=parse_text(data,expected))
            else:r['status']='decoded_unparsed_kind'
        except (ValueError,UnicodeError,struct.error) as ex:r.update(status='unsupported_layout',error=str(ex))
        progress(f"{e['name']} | {r['status']}")
    bytrack=defaultdict(list)
    for link in links:
        for t in link['track_candidates']:bytrack[t['bank'],t['source'],t['source_file'],t['subsong']].append(dict(resource_id=link['resource_id'],path=link['path'],path_offset=link['path_offset'],references=link['references'],match_status=link['status']))
    mapping=[]
    for t in report['tracks']:
        mapping.append(dict(t,scenario_path_evidence=bytrack[t['bank'],t['source'],t['source_file'],t['subsong']],new_official_cover_confirmed=False,auto_apply=False))
    summary=dict(selected=len(records),counts=dict(Counter(r['status'] for r in records)),decoded=sum('decoded_sha256' in r for r in records),chapter_commands=sum(len(r['structure']['commands']) for r in records if r['status']=='chapter_parsed'),audio_paths=sum(len(r['structure']['audio_paths']) for r in records if r['status']=='chapter_parsed'),text_records=sum(r['text_info']['record_count'] for r in records if r['status']=='text_parsed'),bgm_paths=len(links),unique_track_paths=sum(l['status']=='unique_historical_track' for l in links),dependency_bank_hits=len(dep_links),new_confirmed_ordinary_covers=0)
    meta={k:report[k] for k in ('game_version','resource_version','index_sha256','extractor_sha256','extractor_version','observations_sha256')}
    return dict(schema=1,version=VERSION,**meta,scope=scope,summary=summary,records=records,bgm_path_links=links,dependency_bank_links=dep_links),dict(schema=1,version=VERSION,**meta,research_only=True,auto_apply=False,scope='sample-derived path and name candidates; no official BGM cover claim',records=mapping)

def acquire(report,index,dest,roots,scope,progress=print,cancel=None,confirmed=False):
    if not confirmed:raise ValueError('需要明确确认')
    root=td.root_path(dest,None)
    for base in roots:
        base=Path(base).resolve()
        if root==base or root.is_relative_to(base) or base.is_relative_to(root):raise ValueError('研究目录和资源根重叠')
    byid={e['id']:e for e in index['entries']}; items=[];seen=set()
    for c in select(report,scope):
        e=byid[c['entry']['id']];rel.check_sample_entry(e)
        if rel.fingerprint(e)!=c['entry']:raise ValueError('资源指纹变化')
        if e['file'] in seen:continue
        seen.add(e['file']);items.append(e)
    if not items or len(items)>1000 or sum(e['size'] for e in items)>8*1024*1024:raise ValueError('研究样本超限（1000项/8MiB）')
    # Reuse already present verified samples via read-only copying to a fresh owned research directory.
    root.mkdir(parents=True,exist_ok=False)
    (root/td.MARKER).write_text(td.MARKER_TEXT,encoding='utf-8',newline='\n')
    copied=0
    for e in items:
        for base in roots:
            try:
                td.dest_path(base,e)
                p=local_path(base,e)
                if p is None:continue
                payload(p,e);data=p.read_bytes()
                if len(data)!=e['size'] or (e.get('sha256') and digest(data)!=e['sha256'].lower()):continue
                rel.sample_header(e,data[:16]);destfile=td.dest_path(root,e);destfile.parent.mkdir(parents=True,exist_ok=True)
                with destfile.open('xb') as f:f.write(data)
                copied+=1;break
            except (OSError,ValueError):continue
    rows=[dict(entry=e,state=rel.sample_state(root,e)) for e in items];c=Counter(r['state'] for r in rows)
    plan=dict(rows=rows,files=len(rows),missing=c['missing'],existing=c['existing'],conflict=c['conflict'],bytes=sum(r['entry']['size'] for r in rows if r['state']=='missing'),total_bytes=sum(e['size'] for e in items))
    result=td.execute(plan,root,progress,cancel=cancel or threading.Event(),workers=4,state_check=rel.sample_state,header_check=rel.sample_header);result['copied_local']=copied;return result

def write(report,mapping,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    for name,obj in [('scenario_analysis.json',report),('bgm_mapping.json',mapping)]:
        (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (out/'bgm_paths.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['resource_id','path','offset','candidate_count','status','reference_offsets'])
        for l in report['bgm_path_links']:w.writerow([l['resource_id'],l['path'],l['path_offset'],len(l['track_candidates']),l['status'],';'.join(str(r['offset']) for r in l['references'])])
    (out/'研究摘要.md').write_text('# BGM 剧情调用研究\n\n'+report['resource_version']+'\n\n'+ '\n'.join(f'- {k}: {v}' for k,v in report['summary'].items())+'\n\n指令字段仅为样本推断；不自动应用任何封面。\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',required=True,type=Path);p.add_argument('--extractor',required=True,type=Path);p.add_argument('--root',required=True,action='append',type=Path);p.add_argument('--scope',choices=('priority','all'),default='all');p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    if any(not (r/'D').is_dir() for r in a.root):p.error('资源根必须包含 D 子目录')
    index,report=new_report(a.index,a.extractor);r,m=scan(report,index,a.root,a.scope);write(r,m,a.output);print(json.dumps(r['summary'],ensure_ascii=False,indent=2))
if __name__=='__main__':main()
