"""Real-index comparison with the old mapping as validation oracle ONLY.
No actual game audio/image content or Windows build is tested.
"""
import argparse,hashlib,json,sys,tempfile,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import music_index as m
import target_download as d
from music_extensions import validated_runway,automatic_runway

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--extractor',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    index=m.read_json(a.index)
    with zipfile.ZipFile(a.extractor) as z:
        names=json.loads(z.read('song-names.json')); mapping=json.loads(z.read('runway_mapping.json')); manifest=json.loads(z.read('export-manifest.json'))
    digest=hashlib.sha256(a.index.read_bytes()).hexdigest();assert digest==manifest['index_sha256']
    assert m.version(index)==m.version(names)==m.version(mapping)
    auto,issues=automatic_runway(index,names['songs']);old=validated_runway(index,mapping)
    assert not issues and set(auto)==set(old) and len(auto)==93
    for c,(row,e,j) in auto.items():
        assert (e,j)==old[c][1:]
        if row['song_id']:assert row['title']==old[c][0]['title']
    obs=m.read_json(Path(m.__file__).with_name('bgm_observations.json'))
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'resources';(root/'D').mkdir(parents=True)
        categories=['audio','instrumental','bgm','cover','runway']
        ap=d.plan(index,root,categories=categories);op=d.plan(index,root,categories=categories,runway=mapping)
        assert ap==op and not ap['issues'] and ap['files']==649 and ap['bytes']==1276246485
        for row in ap['rows']:
            e=row['entry'];path=d.dest_path(root,e);path.parent.mkdir(parents=True,exist_ok=True)
            header={'acb':b'@UTF','awb':b'AFS2','png':b'UnityFS\0'}[e['type']]
            if e['resource_type']==1:header=b'\0'*4+header
            with path.open('wb') as f:f.write(header);f.truncate(e['size'])
        auto_s,report=m.build(root,index,names,Path(t)/'cache',observations=obs)
        old_s,legacy=m.build(root,index,names,Path(t)/'cache',runway=mapping,observations=obs)
        def without_evidence(rows):return [{k:v for k,v in s.items() if k!='Evidence'} for s in rows]
        assert without_evidence(auto_s)==without_evidence(old_s) and report['details']==legacy['details']
        assert len(auto_s)==586 and len({s['Id'] for s in auto_s})==586 and not report['issues']
        assert report['counts']['runway_auto_associated']==93 and report['counts']['runway_mapping_validated']==0
        assert all(s['Title']!=s['Id'] for s in auto_s if s['Category']=='runway')
        assert not any('900_dresso' in s['Id'] for s in auto_s)
        skip=d.plan(index,root,categories=categories);assert skip['missing']==0 and skip['existing']==649
        no_names,no_report=m.build(root,index,None,Path(t)/'cache',observations=obs)
        assert sum(s['Category']=='runway' for s in no_names)==92 and all(s['Title']==s['Id'] for s in no_names if s['Category']=='runway')
        result=dict(scope='actual JSON; no mapping supplied to new path; legacy mapping is comparison oracle; sparse header/size placeholders only',index_sha256=digest,resource_version=index['resource_version'],auto_rows=len(auto),matched_original_titles=92,matched_audio_and_jacket_entries=93,unique_song_ids=len(auto_s),counts=report['counts'],plan={k:ap[k] for k in ('songs','files','bytes','category_groups','issues')},existing_skip=skip['existing'],no_names_runway=92,pass_offline=True)
        a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
