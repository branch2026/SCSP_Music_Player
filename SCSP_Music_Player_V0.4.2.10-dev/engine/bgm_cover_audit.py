"""Read-only same-version BGM cover evidence audit; no automatic artwork assignment."""
import argparse, hashlib, json, re, zipfile
from collections import defaultdict
from pathlib import Path, PurePosixPath
from bgm_research import inspect, IMAGE_TYPES
from music_extensions import historical_tracks, validated_runway
from music_index import read_json


def audit(index, master, localize, runway, observations):
    base=inspect(index)
    tracks=historical_tracks(index,observations)
    names=set(tracks)
    for items in tracks.values():
        for _,t in items:
            names.update(v.strip().casefold() for v in (t.get('name') or '').split(';') if v.strip())
    exact=[]; rejected=[]; ui=[]
    for e in index['entries']:
        for f in ('name','contents','content_addresses'):
            for v in [e['name']] if f=='name' else e.get(f,[]):
                if not isinstance(v,str):continue
                p=PurePosixPath(v.replace('\\','/').casefold()); n=p.stem
                if p.suffix.lstrip('.') not in IMAGE_TYPES:continue
                norm=re.sub(r'^(?:music_)?(?:jacket|cover|artwork|thumbnail|thumb|icon|banner)[_-]','',n)
                norm=re.sub(r'[_-](?:jacket|cover|artwork|thumbnail|thumb|icon|banner)$','',norm)
                if norm in names:
                    hit=dict(entry_id=e['id'],field=f,value=v,matched=norm)
                    if norm.isdecimal():rejected.append(dict(hit,reason='numeric track label is not a song ID relation'))
                    else:exact.append(hit)
                if f=='name' and not re.fullmatch(r'music_jacket_\d+',n) and re.search(r'(?:^|[_/])(?:bgm|sound|music|runway)[_-](?:jacket|cover|artwork|thumbnail|icon|banner)|(?:^|[_/])(?:jacket|cover)[_-](?:bgm|sound|runway)',str(p)):
                    ui.append(dict(id=e['id'],name=e['name'],file=e['file'],size=e['size']))
    # All scalar strings in structurally parsed tables: exact cue-sheet/cue hits only.
    master_hits=defaultdict(list); fields=set()
    for table,collection in master.items():
        if not isinstance(collection,dict):continue
        for row in collection.get('rows',[]):
            values=row.get('values',{})
            for field,value in values.items():
                if isinstance(value,str) and value.casefold() in names:
                    master_hits[table].append(dict(field=field,value=value,offset=row.get('offset'),id=values.get('Id')))
                    fields.add((table,field))
    mapping=validated_runway(index,runway)
    theme=mapping.get('bgm_shinyrunway2025')
    master_runway=[row['values'] for row in master.get('RunwayBgms',{}).get('rows',[])]
    source_rows={(v['Id'],v['MstSongId'],v['CueSheet'].casefold()) for v in master_runway}
    mapping_rows={(r['record_id'],r['song_id'],r['audio_code'].casefold()) for r,_,_ in mapping.values()}
    if source_rows!=mapping_rows or len(master_runway)!=len(mapping):raise ValueError('RunwayBgms 与映射的身份记录不一致')
    title_rows=[]
    for row in master.get('TitleBackgrounds',{}).get('rows',[]):
        v=row['values']; sheet=v.get('BgmCueSheetName',''); cue=v.get('BgmCueName','');key=v.get('BackgroundKey','')
        if str(sheet).casefold() in names or str(cue).casefold() in names:
            title_rows.append(dict(sheet=sheet,cue=cue,background_key=key,background_type=v.get('BackgroundType'),begin=v.get('BeginDate'),end=v.get('EndDate')))
    return dict(game_version=index['game_version'],resource_version=index['resource_version'],index_entries=len(index['entries']),historical_banks=len(tracks),historical_tracks=sum(map(len,tracks.values())),old_candidate_count=base['counts']['candidate_resources'],bank_name_image_hits=base['direct_image_hits'],bank_or_track_image_hits=exact,rejected_numeric_collisions=rejected,ui_image_candidates=ui,master_exact_hits=dict(master_hits),master_exact_fields=sorted(fields),title_background_context=title_rows,localize_bgm_tables={k:len(v) for k,v in localize.items() if 'bgm' in k.casefold()},runway_records=len(mapping),master_runway_identity_matches=len(source_rows),theme_master_rows=[v for v in master_runway if v['MstSongId']==0],theme_cover_candidate=theme[2]['name'] if theme else None,theme_cover_file=theme[2]['file'] if theme else None,conclusion='Only same-version index/mapping evidence; title backgrounds, UI icons and name hits are not verified covers. No ordinary BGM cover assignment.',scope='offline metadata only; no new game bundle or audio decoded')


def main():
    p=argparse.ArgumentParser(description='同版 BGM 封面证据审计（只读）');p.add_argument('--index',type=Path,required=True);p.add_argument('--extractor',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    index=read_json(a.index);digest=hashlib.sha256(a.index.read_bytes()).hexdigest()
    with zipfile.ZipFile(a.extractor) as z:
        manifest=json.loads(z.read('export-manifest.json'))
        if manifest['index_sha256']!=digest or manifest['gameVersion']!=index['game_version'] or manifest['resourceVersion']!=index['resource_version']:raise ValueError('Extractor 索引哈希或完整版本不一致')
        master,loc,runway=(json.loads(z.read(f)) for f in ('master-tables.json','localize-tables.json','runway_mapping.json'))
    result=audit(index,master,loc,runway,read_json(Path(__file__).with_name('bgm_observations.json')));result['index_sha256']=digest
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print('BGM 包',result['historical_banks'],'音轨',result['historical_tracks'],'精确名称图像线索',len(result['bank_or_track_image_hits']),'主数据匹配表',list(result['master_exact_hits']),'标题背景关联',len(result['title_background_context']))
if __name__=='__main__':main()
