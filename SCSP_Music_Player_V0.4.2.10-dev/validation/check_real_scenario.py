"""Reproduce from user's raw sample root, never from historical parsed results."""
import argparse, json, sys, tempfile, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
import bgm_scenario_research as s

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--extractor',type=Path,required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--old-report',type=Path,required=True);a=p.parse_args()
    index,report=s.new_report(a.index,a.extractor);r,m=s.scan(report,index,[a.root]);assert r['summary']['decoded']==10
    assert r['summary']['counts']=={'chapter_parsed':4,'text_parsed':4,'missing':596,'deps_parsed':2};assert r['summary']['chapter_commands']==630 and r['summary']['audio_paths']==5 and r['summary']['text_records']==117
    assert len(m['records'])==237 and sum(bool(t['scenario_path_evidence']) for t in m['records'])==1
    with zipfile.ZipFile(a.old_report) as z:old=json.loads(z.read('bgm_relation_candidates.json'))
    assert {v['id']:v['decoded_sha256'] for v in r['records'] if 'decoded_sha256' in v}=={v['id']:v['decoded_sha256'] for v in old['local_scan']['records']}
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'samples'
        # All ten original samples available locally. Network explicitly forbidden for this test.
        with patch('target_download.create_transport',side_effect=AssertionError('network not permitted')):
            result=s.acquire(report,index,dest,[a.root],'priority',confirmed=True)
        assert result['copied_local']==10 and result['downloaded']==0 and result['skipped']==10
        again,m2=s.scan(report,index,[dest]);assert again==r and m2==m
        s.write(r,m,Path(tmp)/'a');s.write(again,m2,Path(tmp)/'b')
        for f in (Path(tmp)/'a').iterdir():assert f.read_bytes()==(Path(tmp)/'b'/f.name).read_bytes()
    print('PASS: 10 decoded hashes; 4 chapter roundtrips; 2 deps roundtrips; 117 text records; 1 unique historical track path; 10 local copies without network; 4 deterministic outputs; 596 missing explicitly recorded.')
if __name__=='__main__':main()
