"""SCSP Music Player adapter, GPL-3.0. Local-only catalog matching.
Uses SCSP-Resource-Downloader v0.1.6 (see upstream notice).
"""
import argparse, hashlib, json, re, sys
from collections import defaultdict, Counter
from pathlib import Path, PurePosixPath
import scsp_download as core
from resource_taxonomy import classify_resource
from music_extensions import validated_runway, historical_tracks, automatic_runway

KEY = re.compile(r'[A-Z2-7]{26}')
CODE = re.compile(r'\d{3}_[a-z0-9]+')

# Shared by import and download. Use the upstream taxonomy rather than broad
# substring matching; inst_event_N is deliberately not treated as instrumental.
def bank_category(entry):
    stem=PurePosixPath(entry['name'].casefold()).stem
    cat=classify_resource(entry)['category']
    if CODE.fullmatch(stem) and cat=='audio_song': return 'audio'
    if re.fullmatch(r'\d{3}_[a-z0-9]+_(?:bgm|inst)',stem) and cat=='audio_instrumental': return 'instrumental'
    if cat=='audio_bgm' and re.fullmatch(r'bgm_[a-z0-9_]+',stem): return 'bgm'
    return None

def parent_code(code):
    return re.sub(r'_(?:bgm|inst)$','',code) if re.fullmatch(r'\d{3}_[a-z0-9]+_(?:bgm|inst)',code) else code

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def save_json(path, obj):
    core.write_json(Path(path), obj)

def local_path(root, entry):
    key = entry['file']
    if not KEY.fullmatch(key) or core.real_name(entry) != key:
        raise ValueError('索引资源名校验失败: '+str(key))
    p = root / 'D' / key[:2] / key
    try:
        if p.is_file() and p.stat().st_size == entry['size']:
            return p
    except OSError:
        pass
    return None

def payload(path, entry):
    path = Path(path)
    if path.name != entry['file'] or core.real_name(entry) != entry['file']:
        raise ValueError('资源文件名与索引不一致')
    if not 0 < entry['size'] <= core.MAX_FILE or path.stat().st_size != entry['size']:
        raise ValueError('资源大小变化或超限: '+str(path))
    data = path.read_bytes()
    if len(data)!=entry['size'] or (entry.get('sha256') and hashlib.sha256(data).hexdigest()!=entry['sha256']):
        raise ValueError('资源大小或 SHA-256 校验失败: '+str(path))
    return core.decode_asset(entry,data)

def version(data): return (data.get('game_version'),data.get('resource_version'))

def cover_keys(entry):
    # Verified against the user-provided v2.20.0 catalog: numeric jacket IDs, no zero padding.
    if entry['type'].casefold() != 'png':
        return
    name=entry['name']
    match=re.fullmatch(r'music_jacket_([1-9][0-9]*)\.png',PurePosixPath(name).name,re.I)
    if match:
        yield int(match[1]),name

def build(root,index,names,cover_dir,progress=lambda msg:None, extract_covers=False, extra_root=None, runway=None, observations=None):
    # SCSP raw resources share one catalog key space. Resolve each required file
    # independently; an ACB, its AWB and its jacket may live in different roots.
    roots=[]
    for candidate in (root,extra_root):
        if candidate is None or not str(candidate).strip(): continue
        candidate=Path(candidate).resolve()
        if not (candidate/'D').is_dir(): raise ValueError('资源目录必须包含 D 子目录: '+str(candidate))
        if candidate not in roots: roots.append(candidate)
    if not roots: raise ValueError('请选择游戏资源目录或独立资源目录（包含 D 子目录）')
    cover_dir=Path(cover_dir).resolve()
    def locate(entry):
        for base in roots:
            path=local_path(base,entry)
            if path is None: continue
            # Keep legacy single-root behavior. When two roots are available,
            # reject a bad candidate before falling back to the other root.
            if len(roots)>1:
                try:
                    with path.open('rb') as stream:
                        header=stream.read(16)
                    if entry.get('resource_type')==1: header=header[4:]
                    signatures={'acb':(b'@UTF',),'awb':(b'AFS2',),'png':(b'UnityFS\0',b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff')}
                    if entry.get('resource_type') in (0,1,64) and entry['type'] in signatures and not header.startswith(signatures[entry['type']]): continue
                    if entry.get('sha256') and hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256'].lower(): continue
                except OSError: continue
            return path
        return None
    if index.get('schema')!=1 or not isinstance(index.get('entries'),list) or not all(version(index)):
        raise ValueError('不支持的资源索引格式或缺少版本')
    entries=index['entries']; issues=[]; counts=Counter()
    localized={}
    if names is None: issues.append('缺少 song-names.json：仅显示内部歌曲代码')
    elif not isinstance(names,dict) or not all(version(names)) or not isinstance(names.get('songs'),dict):
        issues.append('song-names.json 格式无效：仅显示内部歌曲代码')
    elif names['game_version']!=index['game_version']:
        issues.append('song-names.json 游戏版本不匹配：拒绝使用名称表')
    else:
        localized=names['songs']
        if names['resource_version']!=index['resource_version']:
            issues.append('song-names.json 资源版本不同：按歌曲代码及 ID 逐项匹配；名称可能不是最新')
    runway_rows={}
    if runway is not None:
        try: runway_rows=validated_runway(index,runway)
        except (ValueError,KeyError,TypeError,AttributeError) as e: issues.append('RUNWAY 映射已拒绝: '+str(e))
    else:
        runway_rows, runway_issues=automatic_runway(index,localized)
        issues.extend('RUNWAY 自动关联已跳过 '+r['code']+': '+r['error'] for r in runway_issues)
    track_rows=historical_tracks(index,observations) if observations is not None else {}
    families={s['code'] for s in core.discover_songs(entries)}
    by_name=defaultdict(list); banks=defaultdict(list); covers=defaultdict(list)
    for e in entries:
        kind=e['type'].lower(); name=e['name'].casefold()
        if kind in ('acb','awb'):
            by_name[name].append(e)
            stem=PurePosixPath(name).stem
            if bank_category(e) or (stem in runway_rows and e['type']=='acb' and e==runway_rows[stem][1]):
                banks[stem].append(e)
        if kind in ('png','jpg','jpeg','asset'):
            for k,n in cover_keys(e): covers[k].append((e,n))
    def category_for(e):
        return bank_category(e) or 'runway'
    songs=[]; details=[]; cover_dir.mkdir(parents=True,exist_ok=True)
    for i,(code,group) in enumerate(sorted(banks.items(),key=lambda item: ({'audio':0,'instrumental':1,'bgm':2,'runway':3}[category_for(item[1][0])],item[0]))):
        if i%10==0: progress(f'音乐包及封面处理 {i}/{len(banks)}')
        # Prefer exact main ACB; AWB-only allowed only when no ACB catalog entry exists.
        acbs=[e for e in group if e['type']=='acb']; awbs=[e for e in group if e['type']=='awb']
        primary=acbs or awbs
        if len(primary)!=1:
            counts['ambiguous']+=1; details.append(dict(code=code,status='ambiguous primary',entries=[e['name'] for e in primary])); continue
        entry=primary[0]; path=locate(entry)
        if path is None:
            counts['missing_or_size_mismatch']+=1; details.append(dict(code=code,status='missing or size mismatch',file=entry['file'])); continue
        side=None; sidepath=None
        if entry['type']=='acb':
            matches=by_name[entry['name'][:-4].casefold()+'.awb']
            if len(matches)>1:
                counts['ambiguous']+=1; details.append(dict(code=code,status='ambiguous AWB')); continue
            if matches:
                side=matches[0];sidepath=locate(side)
                if sidepath is None:
                    counts['missing_awb']+=1;details.append(dict(code=code,status='missing or wrong size AWB',file=side['file']));continue
        category=category_for(entry); parent=parent_code(code)
        if category=='runway': parent=code.removesuffix('_runway')
        meta=localized.get(parent,{})
        title=meta.get('title') if category!='bgm' and isinstance(meta,dict) and type(meta.get('id')) is int and meta.get('id')==int(parent[:3]) else None
        if category=='runway': title=runway_rows[code][0]['title']
        if not isinstance(title,str) or not title.strip():title=code
        evidence='主歌曲包候选（音轨待核验）'
        if title!=code: counts['localized']+=1;counts['localized_'+category]+=1
        elif category!='bgm': counts['name_unmatched_'+category]+=1
        if code in families or title!=code: counts['identity_supported']+=1
        else: evidence='仅命名候选（音轨待核验）'
        if category=='instrumental':
            title=(title if title!=code else parent)+' ['+code.rsplit('_',1)[1].upper()+']'
            evidence='歌曲伴奏音乐（名称规则；默认音轨待核验）'
        elif category=='runway':
            evidence=('RUNWAY 显式映射验证' if runway is not None else 'RUNWAY 索引命名自动关联')+'；封面为候选，默认音轨待核验'
        elif category=='bgm':
            evidence='背景音乐包候选（默认音轨待核验）'
        image=None; cover_status='无封面候选'; cover_resource=None; cover_file=None; cover_native=None; cover_path=None
        matches={(e['id'],n):(e,n) for e,n in (covers[int(parent[:3])] if category!='bgm' else [])}
        if code in runway_rows:
            ce=runway_rows[code][2]; matches={(ce['id'],ce['name']):(ce,ce['name'])}
        if len(matches)==1:
            ce,cn=next(iter(matches.values())); cover_resource=cn;cover_file=ce['file']
            counts['cover_matched']+=1
            try:
                cp=locate(ce)
                if cp is None:
                    cover_status='封面资源未下载或大小不符'
                    counts['cover_missing']+=1
                else:
                    cover_status='已定位封面，等待 C# 解码'
                    cover_native=ce; cover_path=str(cp)
                    counts['cover_located']+=1
            except Exception as e:
                cover_status='提取失败: '+str(e);counts['cover_failed']+=1
        elif len(matches)>1:
            cover_status='多个候选，拒绝自动关联';counts['cover_ambiguous']+=1
        elif category=='bgm': cover_status='无封面候选' # Preserve existing BGM bank-level counter semantics.
        else: counts['cover_unmatched']+=1
        counts['category_'+category]+=1
        songs.append(dict(Category=category,Id=code,Title=title,Audio=str(path),Cover=image,Kind=entry['type'].upper(),Evidence=evidence,Subsong=1,Native=entry,Companion=side,CompanionAudio=str(sidepath) if sidepath else None))
        details.append(dict(code=code,title=title,category=category,status='local bank candidate',resource=entry['name'],file=entry['file'],awb=side['file'] if side else None,cover=cover_status,cover_resource=cover_resource,cover_file=cover_file,cover_native=cover_native,cover_path=cover_path))
        if category=='bgm' and code in track_rows:
            base_song=songs.pop(); base_detail=details.pop()
            counts['category_bgm']-=1
            for bank,t in track_rows[code]:
                track_path=path if bank==entry else sidepath if bank==side else locate(bank)
                if track_path is None: continue
                n=t['subsong']; kind=bank['type']; track_id=f'{code}__{kind}_{n:04d}'
                label=t.get('name') or code
                track_title=f'{label} [{kind.upper()} #{n}]'
                songs.append(dict(base_song,Id=track_id,Title=track_title,Audio=str(track_path),Kind=kind.upper(),Evidence='历史音轨元数据；当前索引文件标识一致，实际解码待验证',Subsong=n,Native=bank,Companion=side if kind=='acb' else None,CompanionAudio=str(sidepath) if kind=='acb' and sidepath else None,ExactBank=True))
                details.append(dict(base_detail,code=track_id,title=track_title,resource=bank['name'],file=bank['file'],awb=side['file'] if kind=='acb' and side else None,subsong=n,track_metadata=t))
                counts['category_bgm']+=1; counts['bgm_observed_tracks']+=1
        elif category=='bgm': counts['bgm_unexpanded_banks']+=1
    counts['local_candidates']=len(songs);counts['catalog_main_codes']=sum(bank_category(g[0])=='audio' for g in banks.values())
    for category in ('audio','instrumental','bgm','runway'):
        counts['catalog_'+category]=sum(category_for(g[0])==category for g in banks.values())
    counts['runway_mapping_validated']=len(runway_rows) if runway is not None else 0
    counts['runway_auto_associated']=len(runway_rows) if runway is None else 0
    counts['bgm_observation_matched_banks']=len(track_rows)
    if observations is not None and len(track_rows)<counts['catalog_bgm']: issues.append('部分 BGM 未匹配历史元数据，保留按包播放')
    progress(f'音乐包及封面处理 {len(banks)}/{len(banks)}；已定位封面 {counts["cover_located"]}/{len(songs)}')
    return songs,dict(schema=1,game_version=index['game_version'],resource_version=index['resource_version'],name_index_complete=index.get('name_index_complete'),unmapped_files=index.get('unmapped_files'),catalog_entries=len(entries),names_version=dict(game_version=names.get('game_version'),resource_version=names.get('resource_version')) if isinstance(names,dict) else None,resource_roots=[str(base) for base in roots],counts=dict(counts),issues=issues,details=details,verification='按索引文件名和大小匹配；未确认真实曲名、封面或完整歌曲音轨；有 SHA-256 时在实际提取时核对。')

def prepare(request,out):
    song=read_json(request);out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    entry=song['Native']; side=song.get('Companion')
    # Preserve original basename and extension for CRI sidecar lookup.
    name=PurePosixPath(entry['name']).name
    if not re.fullmatch(r'[a-zA-Z0-9_.-]+\.(?:acb|awb)',name,re.I): raise ValueError('无效音频资源名称')
    if side:
        side_name=PurePosixPath(side['name']).name
        if entry['type']!='acb' or side['type']!='awb' or side_name.casefold()!=name[:-4].casefold()+'.awb':raise ValueError('ACB/AWB 配对不一致')
        (out/(name[:-4]+'.awb')).write_bytes(payload(song['CompanionAudio'],side))
    target=out/name; target.write_bytes(payload(song['Audio'],entry)); return target

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('index')
    for key in ('index','output','report','covers'):a.add_argument('--'+key,required=True,type=Path)
    a.add_argument('--root',default='');a.add_argument('--extra-root',default='')
    a.add_argument('--names',type=Path)
    a.add_argument('--runway',type=Path)
    a.add_argument('--skip-covers',action='store_true')
    a=sub.add_parser('prepare');a.add_argument('--request',required=True,type=Path);a.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    if args.command=='index':
        songs,report=build(args.root,read_json(args.index),read_json(args.names) if args.names else None,args.covers,lambda s:print(s,file=sys.stderr,flush=True),extract_covers=not args.skip_covers,extra_root=args.extra_root,runway=read_json(args.runway) if args.runway else None,observations=read_json(Path(__file__).with_name('bgm_observations.json')))
        save_json(args.output,songs);save_json(args.report,report)
        print(json.dumps(report['counts'],ensure_ascii=False))
    else: print(prepare(args.request,args.out))
if __name__=='__main__':
    try:main()
    except Exception as e: print(str(e),file=sys.stderr);sys.exit(1)
