"""GPL-3.0. Offline same-version evidence graph, no playback integration.
Song-code token and scenario prefix joins are candidates, never cover assignments.
Optional local payload scan uses existing validated decoder; no automatic network.
"""
import argparse, csv, hashlib, json, re, zipfile, threading
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from music_index import read_json, version, payload, local_path
from music_extensions import historical_tracks, validated_runway, fingerprint
import scsp_download as core
import target_download as td
from music_index import KEY

SCENARIO = re.compile(r'^bgm_(?:adv_)?(s\d{2}_\d{8})(?:_(\d+))?$')
CHAPTER = re.compile(r'^(s\d{2}_\d{8})_(\d{2})$')
TOKEN = re.compile(r'[a-z0-9]+',re.I)
IMAGE_EXT = {'.png','.jpg','.jpeg','.spriteatlas','.tga'}
OBS = Path(__file__).with_name('bgm_observations.json')

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def load_inputs(index_path, extractor_path):
    index=read_json(index_path); digest=sha(index_path)
    if index.get("schema")!=1 or not isinstance(index.get("entries"),list) or not all(version(index)):raise ValueError("无效资源索引")
    with zipfile.ZipFile(extractor_path) as z:
        required=('export-manifest.json','song-names.json','master-tables.json','localize-tables.json','runway_mapping.json')
        for name in required:
            if z.namelist().count(name)!=1:raise ValueError('缺少或重复 ZIP 成员: '+name)
        manifest,names,master,loc,runway=[json.loads(z.read(n)) for n in required]
    if (manifest['gameVersion'],manifest['resourceVersion'])!=version(index) or manifest['index_sha256']!=digest or version(names)!=version(index) or version(runway)!=version(index):
        raise ValueError('索引 SHA-256 或完整资源版本不一致；拒绝混合研究')
    return index,digest,manifest,names,master,loc,runway

def basename(s):return PurePosixPath(s.replace('\\','/')).name.casefold()
def rows(m,t):return m.get(t,{}).get('rows',[])

def song_links(aliases, by_token):
    """Exact delimited non-numeric tokens only; an explicit numeric prefix must agree."""
    hits={}
    for alias in aliases:
        words=TOKEN.findall(alias.casefold())
        for word in words:
            if word.isdecimal() or word not in by_token:continue
            for song in by_token[word]:
                if words and words[0].isdigit() and int(words[0])!=song['id']:continue
                item=hits.setdefault(song['code'],dict(song,matched_aliases=[]))
                if alias not in item['matched_aliases']:item['matched_aliases'].append(alias)
    return sorted(hits.values(),key=lambda a:a['code'])

def scenario_join(bank):
    m=SCENARIO.fullmatch(bank)
    return (m[1],m[2]) if m else (None,None)

def build(index, names, master, localize, runway, observations):
    matched=historical_tracks(index,observations); run=validated_runway(index,runway)
    by_name=defaultdict(list); by_token=defaultdict(list); by_scenario=defaultdict(list)
    for e in index['entries']:
        by_name[basename(e['name'])].append(e)
        # Only exact chapter names and known payload suffixes. Other assets can be inspected separately.
        if e['catalog']=='root/raw' and e['resource_type'] in (65,66):
            mm=re.fullmatch(r'(s\d{2}_\d{8})_(\d{2})(?:_(deps|storylog))?\.(bytes|json)',e['name'].casefold())
            if mm and (not mm[3] or mm[4]=='bytes'):by_scenario[mm[1]].append((mm[2],mm[3] or 'chapter',e))
    def unique(n,kind):
        found=[e for e in by_name[n] if e['type']==kind]
        return fingerprint(found[0]) if len(found)==1 and core.real_name(found[0])==found[0]['file'] else None
    master_song={r['values']['Id']:r['values'] for r in rows(master,'Songs')}
    for code, song in sorted(names['songs'].items()):
        mm=re.fullmatch(r'(\d{3})_([a-z0-9]+)',code.casefold())
        if not mm or int(mm[1])!=song['id'] or master_song.get(song['id'],{}).get('MvScene','').casefold()!=code.casefold():continue
        by_token[mm[2]].append(dict(code=code,id=song['id'],title=song['title'],audio=unique(code.casefold()+'.acb','acb'),cover_candidate=unique(f"music_jacket_{song['id']}.png",'png')))
    adv=defaultdict(list)
    for r in rows(master,'AdvInfos'):
        name=r['values']['Id'].casefold();mm=CHAPTER.fullmatch(name)
        if mm:adv[mm[1]].append(dict(id=name,offset=r['offset'],chapter=mm[2]))
    # Explicit master row references to a chapter ID, not guessed event ID encoding.
    source_context=defaultdict(list)
    for table in ('EpisodeZeroStories','ExtraStories'):
        field='MstAdvInfoId' if table=='EpisodeZeroStories' else 'ScenarioId'
        for r in rows(master,table):
            value=r['values']; mm=CHAPTER.fullmatch(str(value.get(field,'')).casefold())
            if mm:source_context[mm[1]].append(dict(table=table,field=field,value=value[field],id=value['Id'],offset=r['offset']))
    # Reverse catalog dependency references: exact filename (possible ambiguity retained).
    bank_files={basename(e['name']) for e in index['entries'] if e['type'] in ('acb','awb') and PurePosixPath(e['name'].casefold()).stem in matched}
    cue_names={a.strip().casefold() for tracks in matched.values() for _,t in tracks for a in (t.get('name') or '').split(';') if a.strip() and not a.strip().isdigit()}
    refs=[]
    for e in index['entries']:
        for field in ('dependencies','contents','content_addresses'):
            for v in e.get(field,[]):
                if not isinstance(v,str):continue
                b=basename(v)
                if b in bank_files or b in cue_names:
                    refs.append(dict(owner=e['id'],field=field,value=v,match=b,ambiguous_basename=len(by_name.get(b,[]))>1))
    tracks_out=[]; contexts=[]; plan={}; priority=[]
    for bank, tracks in sorted(matched.items()):
        prefix,part=scenario_join(bank)
        if prefix:
            chapters=sorted(adv.get(prefix,[]),key=lambda c:c['chapter'])
            title_table=next((v for k,v in localize.items() if k.casefold()==f'mladvinfo_title_{prefix}'),{})
            resources=[]
            for chapter,kind,e in sorted(by_scenario[prefix],key=lambda x:(x[0],x[1],x[2]['id'])):
                r=dict(entry=fingerprint(e),kind=kind,chapter=chapter,scenario=prefix,bank=bank,reason='same scenario prefix only; payload not inspected')
                resources.append(r); plan.setdefault(e['id'],dict(r,related_banks=[]))['related_banks'].append(bank)
            contexts.append(dict(bank=bank,scenario=prefix,suffix=part,chapters=[dict(c,title=title_table.get(str(int(c['chapter'])))) for c in chapters],explicit_master_context=source_context[prefix],resource_ids=[r['entry']['id'] for r in resources],status='scenario_prefix_candidate_not_cue_or_cover_verified'))
        for e,t in tracks:
            aliases=[v.strip() for v in (t.get('name') or '').split(';') if v.strip()]
            links=song_links(aliases,by_token)
            theme=bank=='bgm_shinyrunway2025' and bank in run
            tracks_out.append(dict(bank=bank,source=e['name'],source_file=e['file'],subsong=t['subsong'],aliases=aliases,song_candidates=links,scenario=prefix,classification='existing_runway_theme' if theme else 'song_code_candidate' if len(links)==1 else 'ambiguous_song_code' if links else 'unresolved',ordinary_official_cover_confirmed=False,auto_apply=False))
    # Small reproducible first batch: screenshot examples Utakat and MeiMei, plus multi-bank Wcango.
    sample_prefixes=('s42_01890300','s01_08030000','s01_01020000')
    for prefix in sample_prefixes:
        subset=[r for r in plan.values() if r['scenario']==prefix]
        chapters=sorted({r['chapter'] for r in subset})[:2]
        priority.extend(r['entry']['id'] for r in subset if r['chapter'] in chapters and r['kind'] in ('chapter','deps'))
    priority=sorted(set(priority))
    stats=dict(banks=len(matched),tracks=len(tracks_out),unique_song_candidate_tracks=sum(r['classification']=='song_code_candidate' for r in tracks_out),ambiguous_song_candidate_tracks=sum(r['classification']=='ambiguous_song_code' for r in tracks_out),unique_candidate_songs=len({s['code'] for r in tracks_out for s in r['song_candidates']}),tracks_with_candidate_cover=sum(any(s['cover_candidate'] for s in r['song_candidates']) for r in tracks_out),scenario_banks=len(contexts),scenario_banks_with_master=sum(bool(r['chapters']) for r in contexts),scenario_banks_with_payload_candidates=sum(bool(r['resource_ids']) for r in contexts),scenario_payload_candidates=len(plan),scenario_payload_bytes=sum(r['entry']['size'] for r in plan.values()),priority_files=len(priority),priority_bytes=sum(plan[k]['entry']['size'] for k in priority),catalog_exact_references=len(refs),new_confirmed_ordinary_covers=0)
    return dict(schema=1,game_version=index['game_version'],resource_version=index['resource_version'],summary=stats,tracks=tracks_out,scenario_contexts=contexts,catalog_references=refs,payload_candidates=list(sorted(plan.values(),key=lambda r:r['entry']['id'])),priority_ids=priority,scope='catalog, extracted master and historical observations; no new official BGM cover proof; no player assignment')

def scan_decoded(data, names):
    """Exact whole-token byte hits only. Offsets are not parsed field semantics."""
    hits=[]
    for encoding in ('ascii','utf-16-le'):
        # ASCII case insensitive; utf16 exact case insensitive via bytes.lower().
        unit=1 if encoding=='ascii' else 2
        hay=data.lower()
        for name in sorted(set(names),key=str.casefold):
            if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',name):continue
            needle=name.lower().encode(encoding); start=0; count=0
            while count<20:
                pos=hay.find(needle,start)
                if pos<0:break
                start=pos+len(needle)
                def word(chunk):
                    try:return bool(re.fullmatch(r'[a-z0-9_]',chunk.decode(encoding)))
                    except UnicodeError:return False
                if word(hay[max(0,pos-unit):pos]) or word(hay[start:start+unit]):continue
                hits.append(dict(token=name,encoding=encoding,offset=pos,status='literal_bytes_only'));count+=1
    return hits

def scan_local(report,index,roots,priority_only=False):
    by_id={e['id']:e for e in index['entries']}; tokens=defaultdict(set)
    for t in report['tracks']:
        tokens[t['bank']].add(t['bank']);tokens[t['bank']].update(t['aliases'])
    results=[]; selected=set(report['priority_ids']) if priority_only else None
    for c in report['payload_candidates']:
        e=by_id[c['entry']['id']]
        if selected is not None and e['id'] not in selected:continue
        if fingerprint(e)!=c['entry']:raise ValueError('候选资源指纹变化')
        record=dict(id=e['id'],file=e['file'],status='missing',hits=[])
        try:
            failures=[]
            for root in roots:
                expected=td.dest_path(root,e)
                if not expected.exists():continue
                try:
                    path=local_path(root,e)
                    if path is None:raise ValueError('文件大小不符')
                    data=payload(path,e)
                    record.update(status='decoded',decoded_bytes=len(data),decoded_sha256=hashlib.sha256(data).hexdigest(),hits=scan_decoded(data,set().union(*(tokens[b] for b in c['related_banks']))))
                    break
                except Exception as ex:failures.append(str(ex))
            if failures:record['local_errors']=failures
            if failures and record['status']!='decoded':record.update(status='error',error='; '.join(failures))
        except Exception as ex:record.update(status='error',error=str(ex))
        results.append(record)
    return dict(scope='literal token matches only; not a parsed cue relationship',counts=dict(Counter(x['status'] for x in results)),literal_hits=sum(len(x['hits']) for x in results),records=results)

def check_sample_entry(e):
    if e.get('catalog')!='root/raw' or e.get('resource_type') not in (65,66) or e.get('type') not in ('json','bytes') or not KEY.fullmatch(e.get('file','')) or core.real_name(e)!=e['file'] or type(e.get('size')) is not int or not 0<e['size']<=1024*1024:
        raise ValueError('优先样本资源类型、名称或大小无效')
    if e.get('sha256') and not re.fullmatch(r'[a-fA-F0-9]{64}',e['sha256']):raise ValueError('哈希格式无效')

def sample_header(e,head):
    check_sample_entry(e)
    if e['resource_type']==65 and not bytes(head).startswith(b'\x04\x22\x4d\x18'):raise ValueError('类型65非标准 LZ4 帧')

def sample_state(root,e):
    check_sample_entry(e);p=td.dest_path(root,e)
    if not p.exists():return 'missing'
    try:
        if not p.is_file() or p.stat().st_size!=e['size']:return 'conflict'
        with p.open('rb') as f:sample_header(e,f.read(16))
        if e.get('sha256') and sha(p).lower()!=e['sha256'].lower():return 'conflict'
        return 'existing'
    except (OSError,ValueError):return 'conflict'

def acquire_samples(report,index,dest,roots=(),progress=print,cancel=None,confirmed=False):
    """Explicitly confirmed, bounded priority sample only. Never writes existing game roots."""
    if not confirmed:raise ValueError('需要明确确认获取优先样本')
    root=td.root_path(dest,None)
    for r in roots:
        r=Path(r).resolve()
        if root==r or root.is_relative_to(r) or r.is_relative_to(root):raise ValueError('研究目录与已有资源目录重叠')
    by_id={e['id']:e for e in index['entries']};priority=set(report['priority_ids']);rows=[];seen=set()
    for c in report['payload_candidates']:
        if c['entry']['id'] not in priority:continue
        e=by_id[c['entry']['id']];check_sample_entry(e)
        if fingerprint(e)!=c['entry']:raise ValueError('样本资源指纹不一致')
        if e['file'] in seen:continue
        seen.add(e['file']);rows.append(dict(entry=e,state=sample_state(root,e)))
    if not rows or len(rows)>24 or sum(r['entry']['size'] for r in rows)>2*1024*1024:raise ValueError('优先样本数量或容量超限')
    c=Counter(r['state'] for r in rows)
    plan=dict(rows=rows,files=len(rows),missing=c['missing'],existing=c['existing'],conflict=c['conflict'],bytes=sum(r['entry']['size'] for r in rows if r['state']=='missing'),total_bytes=sum(r['entry']['size'] for r in rows))
    return td.execute(plan,root,progress,cancel=cancel or threading.Event(),workers=1,state_check=sample_state,header_check=sample_header)

def write_outputs(report,out):
    out.mkdir(parents=True,exist_ok=False)
    (out/'bgm_relation_candidates.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (out/'song_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['bank','source','subsong','cue','candidate_code','candidate_title','candidate_cover','status'])
        for t in report['tracks']:
            for s in t['song_candidates']:w.writerow([t['bank'],t['source'],t['subsong'],'; '.join(t['aliases']),s['code'],s['title'],(s['cover_candidate'] or {}).get('name',''),'candidate_only'])
    with (out/'scenario_payload_plan.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['priority','scenario','chapter','kind','id','file','size','resource_type','related_banks'])
        for c in report['payload_candidates']:
            e=c['entry'];w.writerow([e['id'] in report['priority_ids'],c['scenario'],c['chapter'],c['kind'],e['id'],e['file'],e['size'],e['resource_type'],';'.join(c['related_banks'])])
    summary='\n'.join(f'- {k}: {v}' for k,v in report['summary'].items())
    (out/'研究摘要.md').write_text('# BGM 原版资源关联专项研究\n\n'+report['resource_version']+'\n\n'+summary+'\n\n所有候选均不自动应用于播放器；未证实普通 BGM 原版封面。\n'+('本地扫描：'+str(report['local_scan']['counts'])+'；字节命中 '+str(report['local_scan']['literal_hits'])+'（未解析字段语义）。\n' if 'local_scan' in report else '未提供本地剧情数据。\n'),encoding='utf-8')

def run(index_path, extractor_path, out, roots=(), priority_only=False):
    index,digest,manifest,names,master,loc,runway=load_inputs(index_path,extractor_path)
    report=build(index,names,master,loc,runway,read_json(OBS))
    report.update(index_sha256=digest,extractor_sha256=sha(extractor_path),extractor_version=manifest['parserVersion'],observations_sha256=sha(OBS))
    if roots:
        roots=[Path(r).resolve() for r in roots]
        if any(not (r/'D').is_dir() for r in roots):raise ValueError('本地资源根目录必须包含 D 子目录')
        report['local_scan']=scan_local(report,index,roots,priority_only)
    write_outputs(report,Path(out));return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',required=True,type=Path);p.add_argument('--extractor',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--root',action='append',type=Path,default=[]);p.add_argument('--priority-only',action='store_true');a=p.parse_args()
    report=run(a.index,a.extractor,a.output,a.root,a.priority_only);print(json.dumps(report['summary'],ensure_ascii=False,indent=2))
if __name__=='__main__':main()
