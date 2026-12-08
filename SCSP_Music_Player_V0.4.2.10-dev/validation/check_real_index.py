"""Offline real-index regression, using sparse size/header placeholders only (NOT audio)."""
import argparse, hashlib, json, sys, tempfile, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import music_index as m
import target_download as d
from music_extensions import validated_runway,historical_tracks

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--extractor',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    index=m.read_json(a.index); digest=hashlib.sha256(a.index.read_bytes()).hexdigest()
    with zipfile.ZipFile(a.extractor) as z:
        names=json.loads(z.read('song-names.json'));runway=json.loads(z.read('runway_mapping.json'));manifest=json.loads(z.read('export-manifest.json'))
    assert digest==manifest['index_sha256'];assert m.version(index)==m.version(names)==m.version(runway)
    observations=m.read_json(Path(m.__file__).with_name('bgm_observations.json'))
    mapping=validated_runway(index,runway);tracks=historical_tracks(index,observations)
    assert len(mapping)==93 and len(tracks)==71 and sum(map(len,tracks.values()))==237
    with tempfile.TemporaryDirectory() as td:
        base=Path(td); root=base/'resources';root.mkdir();(root/'D').mkdir()
        old=d.plan(index,root,categories=['audio','instrumental','bgm','cover'])
        plan=d.plan(index,root,categories=['audio','instrumental','bgm','cover','runway'],runway=runway)
        assert not plan['issues'] and not old['issues']
        for row in plan['rows']:
            e=row['entry'];path=d.dest_path(root,e);path.parent.mkdir(parents=True,exist_ok=True)
            header={'acb':b'@UTF','awb':b'AFS2','png':b'UnityFS\0'}[e['type']]
            if e['resource_type']==1:header=b'\0'*4+header
            with path.open('wb') as f:f.write(header);f.truncate(e['size'])
        songs,report=m.build(root,index,names,base/'cache',runway=runway,observations=observations)
        counts=report['counts'];assert len(songs)==586 and len({s['Id'] for s in songs})==586
        assert [counts['category_'+c] for c in ('audio','instrumental','bgm','runway')]==[193,64,237,92]
        assert counts['localized_audio']==193 and counts['localized_instrumental']==64 and counts['runway_mapping_validated']==93
        assert len(report['details'])==586 and not report['issues']
        assert all(s.get('ExactBank') for s in songs if s['Category']=='bgm')
        assert all(s['Native']['type']==s['Kind'].lower() and (s['Companion'] is None if s['Kind']=='AWB' else True) for s in songs if s['Category']=='bgm')
        assert sum(s['Id'].startswith('bgm_shinyrunway2025__') for s in songs)==1
        assert not any('900_dresso' in s['Id'] for s in songs)
        skip=d.plan(index,root,categories=['audio','instrumental','bgm','cover','runway'],runway=runway);assert skip['existing']==plan['files'] and skip['missing']==0
        def summary(p):return {k:p[k] for k in ('songs','files','bytes','category_groups','issues','sha256')}
        result=dict(index_sha256=digest,index_entries=len(index['entries']),game_version=index['game_version'],resource_version=index['resource_version'],extractor_version=manifest['parserVersion'],scope='real JSON / sparse size and signature placeholders, no game audio or image bytes decoded',counts=counts,old_plan=summary(old),expanded_plan=summary(plan),skip_files=skip['existing'],unique_ids=len(songs),result='PASS_OFFLINE_METADATA')
        a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
