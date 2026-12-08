"""Index-only audit of atlas member names and direct RUNWAY UI dependencies.
Does not assert that an uninspected image lacks a cover.
"""
import argparse,json,re,hashlib
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    index=json.loads(a.index.read_text(encoding='utf-8-sig'));entries=index['entries']
    visual=re.compile(r'bgm|jacket|no_?image|no_?cover|music_?cover|soundtrack|jukebox|record|gramophone',re.I)
    ui=re.compile(r'bgm(?!odel)|soundtrack|jukebox|music_?player|music_?room|sound_?room|music_?gallery|sound_?gallery|sound_?test',re.I)
    atlases=[dict(name=e['name'],file=e['file'],contents=len(e.get('contents',[])),addresses=len(e.get('content_addresses',[])),member_hits=[n for n in e.get('contents',[]) if visual.search(n)],address_hits=[n for n in e.get('content_addresses',[]) if visual.search(n)]) for e in entries if e['type']=='spriteatlas']
    prefabs=[dict(name=e['name'],file=e['file'],size=e['size'],dependencies=e.get('dependencies',[])) for e in entries if e['type']=='prefab' and ui.search(e['name'])]
    runway=[e for e in entries if e['name'].casefold()=='runwaybgmsettingpopupview.prefab'];assert len(runway)==1
    deps=runway[0]['dependencies']; direct=[n for n in deps if n.lower().endswith('.png')]
    report=dict(scope='index metadata only; names do not establish absence, UI behavior or actual image pixels',index_sha256=hashlib.sha256(a.index.read_bytes()).hexdigest(),resource_version=index['resource_version'],atlas_count=len(atlases),listed_members=sum(x['contents'] for x in atlases),listed_addresses=sum(x['addresses'] for x in atlases),atlases=atlases,prefab_name_candidates=prefabs,runway_direct_dependencies=deps,runway_direct_png_dependencies=direct,ordinary_bgm_original_cover_confirmed=0)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({k:report[k] for k in ('atlas_count','listed_members','listed_addresses','ordinary_bgm_original_cover_confirmed')},ensure_ascii=False));print('prefab name candidates:',[e['name'] for e in prefabs]);print('atlas hits:',[(e['name'],e['member_hits']) for e in atlases if e['member_hits']])
if __name__=='__main__':main()
