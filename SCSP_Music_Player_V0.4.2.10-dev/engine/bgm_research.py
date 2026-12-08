"""Read-only SCSP BGM research. No inferred cover assignment or network downloads."""
import argparse
from collections import defaultdict, Counter
from datetime import datetime
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
import threading
import uuid
from music_index import bank_category, local_path, payload, read_json
from decode_bank import metadata
from scsp_download import write_json

IMAGE_TYPES = {'png','jpg','jpeg','tga','webp','dds','sprite','texture2d'}
FOCUS = {'runwaybgmsettingpopupview.prefab','musicselection.spriteatlas','ico_bgmsetting.png',
         'music_jacket_shinyrunway.png','music_type_icon_shinyrunway.png','masterdata.bytes','localizetext.bytes'}
IMAGE_WORD = re.compile(r'(?:^|[_-])(?:jacket|cover|artwork|thumbnail|thumb|icon|banner)(?:$|[_-])',re.I)


def basename(s): return PurePosixPath(s.replace('\\','/')).name.casefold()
def stem(s): return PurePosixPath(basename(s)).stem


def inspect(index, progress=lambda s:None):
    if index.get('schema')!=1 or not index.get('game_version') or not index.get('resource_version') or not isinstance(index.get('entries'),list):
        raise ValueError('不支持的 SCSP 资源索引')
    entries=index['entries']; banks=defaultdict(list); by_name=defaultdict(list); owners=defaultdict(list)
    for e in entries:
        by_name[e['name'].casefold()].append(e)
        for field in ('contents','content_addresses'):
            for v in e.get(field,[]):
                if isinstance(v,str):owners[v.casefold()].append(e)
        if e['type'] in ('acb','awb') and bank_category(e)=='bgm': banks[stem(e['name'])].append(e)
    candidates={}; direct=[]; dependencies=[]; unresolved=[]
    def add(e, why):
        item=candidates.setdefault(e['id'],dict(entry=e,reasons=[]))
        if why not in item['reasons']:item['reasons'].append(why)
    for e in entries:
        n=basename(e['name']); kind=e['type'].casefold()
        if n in FOCUS or re.fullmatch(r'music_type_icon_(?:gray_)?\d+\.png',n): add(e,'音乐界面/主数据候选；未证实 BGM 封面')
        # Search image entry names and embedded image names/addresses, not references in arbitrary meshes.
        for field in ('name','contents','content_addresses'):
            values=[e['name']] if field=='name' else e.get(field,[])
            for v in values:
                if not isinstance(v,str):continue
                b=basename(v); s=stem(b)
                is_image=PurePosixPath(b).suffix.lstrip('.') in IMAGE_TYPES or (field=='name' and kind in IMAGE_TYPES)
                if not is_image:continue
                norm=re.sub(r'^(?:music_)?(?:jacket|cover|artwork|thumbnail|thumb|icon|banner)[_-]','',s)
                norm=re.sub(r'[_-](?:jacket|cover|artwork|thumbnail|thumb|icon|banner)$','',norm)
                if norm in banks:
                    direct.append(dict(bank=norm,entry_id=e['id'],field=field,value=v));add(e,'与 BGM 包同名图像候选；需视觉和引用验证')
                elif s.startswith('bgm_') and IMAGE_WORD.search(s):add(e,'BGM 命名图像候选；关联未验证')
        if n=='runwaybgmsettingpopupview.prefab':
            for dep in e.get('dependencies',[]):
                if not isinstance(dep,str):continue
                found=by_name.get(dep.casefold(),[])
                embedded={x['id']:x for x in owners.get(dep.casefold(),[])}
                dependencies.append(dict(source=e['id'],dependency=dep,matches=[x['id'] for x in found],embedded_owners=sorted(embedded)))
                if len(found)==1 and found[0]['type'] in IMAGE_TYPES:add(found[0],'BGM 设置界面直接引用；非曲目映射证据')
                elif not found and len(embedded)==1:
                    owner=next(iter(embedded.values()))
                    if owner['type'] in ('spriteatlas','png','asset') and PurePosixPath(dep).suffix.lstrip('.') in IMAGE_TYPES:add(owner,'界面引用的图集内资源候选；非曲目映射证据')
                elif len(found)!=1:unresolved.append(dep)
    groups=[dict(code=k,entries=sorted(v,key=lambda e:e['type'])) for k,v in sorted(banks.items())]
    progress(f'索引扫描：{len(entries)} 项；BGM {len(groups)} 包；候选资源 {len(candidates)} 项')
    return dict(schema=1,game_version=index['game_version'],resource_version=index['resource_version'],catalog_entries=len(entries),
                counts=dict(bgm_groups=len(groups),acb=sum(e['type']=='acb' for v in banks.values() for e in v),awb=sum(e['type']=='awb' for v in banks.values() for e in v),candidate_resources=len(candidates),direct_name_hits=len(direct)),
                cover_conclusion='未确认任何 BGM 独立封面；文件名和界面依赖仅是线索',direct_image_hits=direct,
                ui_dependencies=dependencies,unresolved_dependencies=unresolved,candidates=sorted(candidates.values(),key=lambda c:c['entry']['id']),banks=groups)


def locate(roots, entry):
    for root in roots:
        try:
            p=local_path(root,entry)
            if p:return p
        except OSError:continue
    return None


def export_candidates(report, roots, out, progress, stop):
    for item in report['candidates']:
        if stop.is_set():break
        e=item['entry'];item['local_status']='missing';item['exported']=None
        try:
            p=locate(roots,e)
            if p is None:continue
            item['local_status']='size_and_key_match'
            item['local_path']=str(p)
            # Type 66 main data is deliberately copied raw, not decoded here.
            if e['resource_type'] not in (0,1,64):
                item['local_status']='located_raw_not_decoded';continue
            data=payload(p,e)
            ext='.bundle' if data.startswith(b'UnityFS\0') else '.png' if data.startswith(b'\x89PNG\r\n\x1a\n') else '.jpg' if data.startswith(b'\xff\xd8\xff') else None
            if not ext:item['local_status']='unsupported_payload';continue
            name=re.sub(r'[^A-Za-z0-9_.-]','_',basename(e['name']))[:100]
            target=out/'candidate-assets'/(e['file']+'_'+name+ext)
            target.parent.mkdir(exist_ok=True)
            with target.open('xb') as f:
                try:f.write(data)
                except Exception:
                    f.close();target.unlink(missing_ok=True);raise
            item['exported']=str(target.relative_to(out));item['local_status']='exported_for_inspection'
            progress('候选资源导出：'+e['name'])
        except Exception as exc:item['local_status']='error';item['error']=str(exc)


def probe_cli(decoder,args):
    return subprocess.run([str(decoder),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace',timeout=30,cwd=str(Path(decoder).parent),creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))


def probe_metadata(result):
    info=metadata(result)
    if type(info['sample_rate']) is not int or info['sample_rate']<=0 or type(info['samples']) is not int or info['samples']<=0:
        raise ValueError('音轨元数据缺少有效采样率或样本数')
    raw=json.loads(result.stdout.lstrip('\ufeff'))
    info['count_explicit']=bool((raw.get('streamInfo') or {}).get('total'))
    info['duration_seconds']=info['samples']/info['sample_rate']
    return info


def probe_banks(report, roots, decoder, out, progress, stop, all_tracks=False, run=probe_cli):
    for group in report['banks']:
        if stop.is_set():break
        group['probe_status']='not_started';group['probes']=[]
        progress('BGM 探测：'+group['code'])
        entries=group['entries']; types=Counter(e['type'] for e in entries)
        if any(n!=1 for n in types.values()):group['probe_status']='ambiguous';continue
        try:
            paths=[(e,locate(roots,e)) for e in entries]
            if not all(p for _,p in paths):group['probe_status']='missing';continue
            with tempfile.TemporaryDirectory(prefix='bank-',dir=out) as temp:
                prepared=[]
                for e,p in paths:
                    name=group['code']+'.'+e['type']; f=Path(temp)/name;f.write_bytes(payload(p,e));prepared.append(f)
                # Do not merge ACB cue ordinals with AWB wave ordinals or claim official titles.
                for f in prepared:
                    if stop.is_set():break
                    result=dict(source=f.name,tracks=[],errors=[]);group['probes'].append(result)
                    try:
                        info=probe_metadata(run(decoder,['-m','-I','-s','1',f]));result['reported_total']=info['total'];result['tracks'].append(dict(subsong=1,**info))
                        if all_tracks:
                            for n in range(2,info['total']+1):
                                if stop.is_set():break
                                try:result['tracks'].append(dict(subsong=n,**probe_metadata(run(decoder,['-m','-I','-s',str(n),f]))))
                                except Exception as ex:result['errors'].append(dict(subsong=n,error=str(ex)))
                    except Exception as ex:result['errors'].append(dict(subsong=1,error=str(ex)))
                    result['complete']=not stop.is_set() and not result['errors'] and (not all_tracks or len(result['tracks'])==result.get('reported_total'))
            group['probe_status']='cancelled' if stop.is_set() else 'metadata_available' if any(p['tracks'] for p in group['probes']) else 'metadata_failed'
        except Exception as ex:group['probe_status']='error';group['error']=str(ex)
        write_json(out/'BGM_research.json',report)


def run_research(index_path, roots, output_base, probe=False, all_tracks=False, export=False, progress=print, stop=None, decoder=None):
    stop=stop or threading.Event(); roots=[Path(r).resolve() for r in roots if str(r).strip()]
    if any(not (r/'D').is_dir() for r in roots):raise ValueError('资源目录必须包含 D 子目录')
    if (probe or export) and not roots:raise ValueError('探测或导出需要本地资源目录（含 D）')
    output_base=Path(output_base).resolve();out=output_base/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);out.mkdir(parents=True)
    report=inspect(read_json(index_path),progress)
    report['scope']='只读索引和本地资源；不下载、不修改播放器清单；图像及音轨名称不代表官方关联'
    report['probe_requested']=probe;report['all_tracks_requested']=all_tracks;report['state']='running'
    write_json(out/'BGM_research.json',report)
    try:
        if export:export_candidates(report,roots,out,progress,stop)
        if probe and not stop.is_set():
            decoder=Path(decoder or Path(__file__).resolve().parents[1]/'tools'/'vgmstream'/'vgmstream-cli.exe').resolve()
            if not decoder.is_file():raise ValueError('内置 r2168 解码器不存在')
            probe_banks(report,roots,decoder,out,progress,stop,all_tracks)
        report['state']='cancelled' if stop.is_set() else 'complete'
    except Exception as ex:report['state']='error';report['error']=str(ex);raise
    finally:
        write_json(out/'BGM_research.json',report)
        lines=['# SCSP BGM 原版资源研究报告','',f"游戏/资源版本：{report['game_version']} / {report['resource_version']}",f"状态：{report['state']}",str(report['counts']),'',report['cover_conclusion'],'','## 候选资源（不代表封面）']
        lines += [f"- {c['entry']['name']} | {c['entry']['size']} bytes | {c['entry']['file']} | {c.get('local_status','未检查')} | {'；'.join(c['reasons'])}" for c in report['candidates']]
        lines += ['','## 音轨探测（ACB/AWB 分开，不相加）']
        for g in report['banks']:
            lines.append(f"- {g['code']} | {g.get('probe_status','未探测')} | "+' / '.join(f"{p['source']}: {p.get('reported_total','未知')} 条，读取 {len(p['tracks'])} 条" for p in g.get('probes',[])))
        (out/'BGM_research.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    progress('报告目录：'+str(out));return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',required=True,type=Path);p.add_argument('--root',action='append',default=[]);p.add_argument('--output',required=True,type=Path);p.add_argument('--probe',action='store_true');p.add_argument('--all-tracks',action='store_true');p.add_argument('--export',action='store_true');a=p.parse_args()
    run_research(a.index,a.root,a.output,a.probe or a.all_tracks,a.all_tracks,a.export)
if __name__=='__main__':main()
