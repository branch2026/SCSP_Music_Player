"""Offline regression using user-provided historical decoded bundles and current raw files.
No remote CDN calls; optional six original texture PNGs for pixel-exact comparison.
"""
import argparse,collections,hashlib,io,json,sys,tempfile,threading,zipfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import bgm_public_cover_research as r
import target_download as td
from music_index import read_json

def main():
    a=argparse.ArgumentParser();a.add_argument('--index',type=Path,required=True);a.add_argument('--legacy',type=Path,required=True);a.add_argument('--root',type=Path,required=True);a.add_argument('--historical-previews',type=Path);a.add_argument('--output',type=Path,required=True);v=a.parse_args()
    p=r.plan(read_json(v.index));assert len(p['rows'])==52
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);base=tmp/'scan';data=r.scan(p,[v.root],base,v.legacy);assert data['observations']=={'missing':23,'inspected':29};assert data['object_summary']==dict(objects=480,parsed=480,textures=98,previews=98)
        classes=collections.Counter();refs=collections.Counter();textures=[];matches=[];runway=[];atlas_names=[]
        for f in sorted((base/'objects').glob('*.json')):
            for node in json.loads(f.read_text(encoding='utf-8')):
                objects=node['objects'];byid={o['path_id']:o for o in objects}
                for o in objects:
                    classes[str(o['class_id'])]+=1;refs.update(x['resolution'] for x in o.get('references',[]))
                    if o['class_id']==687078895:atlas_names.extend(x for k,x in o['values'].items() if 'm_PackedSpriteNamesToIndex.Array[' in k)
                    if 'preview' in o:
                        item=dict(bundle=f.stem,name=o['name'],path_id=o['path_id'],format=o['values']['m_TextureFormat'],**o['preview']);textures.append(item)
                        ref=v.historical_previews/(o['name']+'.png') if v.historical_previews and o['name'] else None
                        if ref and ref.is_file():
                            with Image.open(ref) as a,Image.open(base/'previews'/item['file']) as b:
                                a=a.convert('RGBA');b=b.convert('RGBA');assert a.size==b.size and a.tobytes()==b.tobytes();matches.append(dict(name=o['name'],size=a.size,rgba_sha256=item['rgba_sha256']))
                    for ref in o.get('references',[]):
                        if ref['field']=='jacketIcon' and ref['resolution']=='local':
                            target=byid[ref['path_id']];texture=[x for x in target.get('references',[]) if x['field']=='m_Texture'];runway.append(dict(bundle=f.stem,source_object=o['path_id'],jacket_ref=ref,texture_refs=texture))
        assert data['cross_bundle_reference_summary']=={'resolved':56,'missing_bundle':234}
        assert len(runway)==1 and runway[0]['texture_refs'][0]['resolution']=='null';assert len(atlas_names)==86
        if v.historical_previews:assert len(matches)==6
        # Same data replay, compare all object reports and image pixel hashes.
        replay=tmp/'replay';again=r.scan(p,[v.root],replay,v.legacy);assert again==data
        assert (base/'cross_bundle_references.json').read_bytes()==(replay/'cross_bundle_references.json').read_bytes()
        for f in (base/'objects').glob('*.json'):assert f.read_bytes()==(replay/'objects'/f.name).read_bytes()
        for f in (base/'previews').glob('*.png'):assert f.read_bytes()==(replay/'previews'/f.name).read_bytes()
        # Actual unchanged td.execute/stream_publish with in-memory transport of three real raw files.
        actual=[row for row in p['rows'] if (td.dest_path(v.root,row['entry'])).is_file()];assert len(actual)==3
        raw={row['entry']['file']:td.dest_path(v.root,row['entry']).read_bytes() for row in actual};first=actual[0]['entry']['file']
        class Resp(io.BytesIO):
            def getcode(self):return 200
        class Transport:
            def __init__(self,truncate):self.truncate=truncate
            def open(self,url,timeout):
                k=url.rsplit('/',1)[-1];b=raw[k];return Resp(b[:-1] if self.truncate and k==first else b)
            def close(self):pass
        dest=tmp/'downloads'
        with patch('target_download.create_transport',side_effect=lambda _:Transport(True)):
            trial=r.acquire(dict(rows=actual),dest,[],lambda _:None,threading.Event())
        assert (trial['downloaded'],trial['failed'],trial['remaining'])==(2,1,0)
        assert not list(dest.rglob('*.part')) and not td.dest_path(dest,actual[0]['entry']).exists()
        with patch('target_download.create_transport',side_effect=lambda _:Transport(False)):
            resumed=r.acquire(dict(rows=actual),dest,[],lambda _:None,threading.Event())
        assert (resumed['downloaded'],resumed['skipped'],resumed['failed'])==(1,2,0)
        assert all(td.dest_path(dest,x['entry']).read_bytes()==raw[x['entry']['file']] for x in actual)
        summary=dict(resource_version=p['resource_version'],index_sha256=hashlib.sha256(v.index.read_bytes()).hexdigest(),legacy_zip_sha256=hashlib.sha256(v.legacy.read_bytes()).hexdigest(),observations=data['observations'],objects=data['object_summary'],classes=dict(classes),reference_counts=dict(refs),cross_bundle_reference_summary=data['cross_bundle_reference_summary'],texture_inventory=textures,atlas_packed_names=atlas_names,runway_jacket_evidence=runway,pixel_exact_comparisons=matches,missing=[dict(name=x['entry']['name'],file=x['entry']['file'],size=x['entry']['size']) for x,y in zip(p['rows'],data['records']) if y['status']=='missing'],replay='exact same report, 29 object files and 98 PNGs',research_queue_mock_transport_real_raw=dict(first=trial,retry=resumed),scope='26 historical decoded bundles and 3 current raw resources; fake transport for fault injection, not CDN or Windows validation; no new ordinary BGM original cover confirmed')
        v.output.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PASS:',data['object_summary'],data['observations'],'six reference image checks' if v.historical_previews else '', 'deterministic replay; actual stream fault injection and resume')
if __name__=='__main__':main()
