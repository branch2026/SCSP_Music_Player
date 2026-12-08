"""Validated RUNWAY mapping and historical BGM observations. No network access."""
from collections import defaultdict
from pathlib import Path
import json, re
import scsp_download as core

FINGERPRINT_FIELDS=('id','name','type','file','size','checksum','seed','resource_type','label_crc')

def fingerprint(e):
    return {k:e.get(k) for k in FINGERPRINT_FIELDS}

def validated_runway(index, mapping):
    if not isinstance(mapping,dict) or any(mapping.get(k)!=index.get(k) for k in ('game_version','resource_version')):
        raise ValueError('RUNWAY 映射完整版本与资源索引不一致')
    records=mapping.get('records')
    if not isinstance(records,list) or not records: raise ValueError('RUNWAY records 无效')
    by_name=defaultdict(list)
    for e in index['entries']:
        if e.get('type') in ('acb','awb','png'): by_name[e['name'].casefold()].append(e)
    def exact(name,key,kind,size=None):
        if not isinstance(name,str): raise ValueError('RUNWAY 资源名称无效')
        matches=by_name[name.casefold()]
        if len(matches)!=1: raise ValueError('RUNWAY 资源缺失或歧义: '+name)
        e=matches[0]
        if e['type']!=kind or e['file']!=key or core.real_name(e)!=key or (size is not None and e['size']!=size):
            raise ValueError('RUNWAY 资源标识或大小不符: '+name)
        return e
    result={}; ids=set()
    for r in records:
        sid=r['song_id']; code=r['audio_code'].casefold(); rid=r['record_id']
        if type(sid) is not int or type(rid) is not int or rid in ids or code in result: raise ValueError('RUNWAY ID 重复或无效')
        if sid==0:
            if code!='bgm_shinyrunway2025': raise ValueError('未知 RUNWAY 主题 BGM')
            cover='music_jacket_shinyrunway.png'
        else:
            if sid<=0 or not re.fullmatch(r'\d{3}_[a-z0-9]+_runway',code) or int(code[:3])!=sid: raise ValueError('RUNWAY 歌曲代码不符: '+code)
            cover=f'music_jacket_{sid}.png'
        if not isinstance(r.get('title'),str) or not r['title'].strip() or r['audio_resource'].casefold()!=code+'.acb' or r['cover_candidate'].casefold()!=cover or type(r['audio_bytes']) is not int or r['audio_bytes']<=0:
            raise ValueError('RUNWAY 字段无效: '+code)
        a=exact(r['audio_resource'],r['audio_file'],'acb',r['audio_bytes']); c=exact(r['cover_candidate'],r['cover_file'],'png')
        result[code]=(r,a,c);ids.add(rid)
    return result

def automatic_runway(index, localized=None):
    """Conservative name-based association; no Extractor mapping or runtime claim.
    Return rows compatible with the legacy consumer and explicit rejection reasons.
    A primary original song and its unique numeric jacket are required.
    """
    localized = localized or {}
    by_name=defaultdict(list)
    for e in index['entries']:
        if e.get('type') in ('acb','awb','png'):
            by_name[e['name'].casefold()].append(e)
    def exact(name, kind):
        matches=by_name.get(name,[])
        if len(matches)!=1: raise ValueError('资源缺失或歧义: '+name)
        e=matches[0]
        if (e['type']!=kind or not isinstance(e.get('file'),str) or not re.fullmatch(r'[A-Z2-7]{26}',e['file'])
            or core.real_name(e)!=e['file'] or type(e.get('size')) is not int or not 0<e['size']<=core.MAX_FILE):
            raise ValueError('资源标识或大小无效: '+name)
        return e
    result={}; issues=[]
    for name in sorted(by_name):
        if re.fullmatch(r'[0-9]{3}_[a-z0-9]+_runway\.acb',name):
            code=name[:-4]; parent=code.removesuffix('_runway'); sid=int(parent[:3]); cover=f'music_jacket_{sid}.png'
        elif name=='bgm_shinyrunway2025.acb':
            code=name[:-4]; parent=None; sid=0; cover='music_jacket_shinyrunway.png'
        else: continue
        try:
            audio=exact(name,'acb'); jacket=exact(cover,'png')
            if parent:
                if sid<=0: raise ValueError('歌曲 ID 无效')
                exact(parent+'.acb','acb')
                meta=localized.get(parent,{})
                title=meta.get('title') if isinstance(meta,dict) and type(meta.get('id')) is int and meta['id']==sid else None
                if not isinstance(title,str) or not title.strip(): title=code
            else: title='Shiny Runway'
            result[code]=(dict(song_id=sid,audio_code=code,title=title,source='index_name_rule',cover_status='candidate_not_runtime_verified'),audio,jacket)
        except (ValueError,KeyError,TypeError,OverflowError,AttributeError) as e:
            issues.append(dict(code=code,error=str(e)))
    return result,issues

def historical_tracks(index, observations):
    """Per-bank match; unchanged full file identity allows cross-resource-version reuse."""
    if not isinstance(observations,dict) or observations.get('schema')!=1 or observations.get('game_version')!=index['game_version']: return {}
    banks=defaultdict(list)
    for e in index['entries']:
        if e.get('type') in ('acb','awb') and e['name'].casefold().startswith('bgm_'):
            banks[Path(e['name'].casefold()).stem].append(e)
    matched={}
    for b in observations.get('banks',[]):
        code=b['code']; entries=banks.get(code,[])
        if sorted((fingerprint(e) for e in entries),key=lambda e:e['name'])!=sorted(b['entries'],key=lambda e:e['name']): continue
        if not all(core.real_name(e)==e['file'] for e in entries): continue
        tracks=[]; seen=set()
        for t in b['tracks']:
            name=t['source']; n=t['subsong']; matches=[e for e in entries if e['name']==name]
            if len(matches)!=1 or type(n) is not int or not 1<=n<=10000 or (name,n) in seen: raise ValueError('BGM 研究音轨无效: '+code)
            seen.add((name,n)); tracks.append((matches[0],t))
        if tracks: matched[code]=tracks
    return matched
