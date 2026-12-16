import itertools,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PREV=HERE.parent/'naugam_frequency_tempering';sys.path.insert(0,str(PREV))
from core import literal,sha

def main():
    begin=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());count=0;outcomes=[]
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    assert sha(HERE/'preflight.json')==r['preflight_sha256']and not r['actual_run']
    for i in range(2):
        src=json.loads((PREV/f'source{i}.json').read_bytes());old=json.loads((PREV/f'control{i}.json').read_bytes());out=json.loads((HERE/f'control{i}.json').read_bytes())
        assert r['outcomes'][i]['sha256']==sha(HERE/f'control{i}.json')
        key=old['selected']['key'][:];assert key==out['initial_key'];score=lambda root:literal(src['rows'],root,[83,33,8,41],[0]*41)['bad']
        error=score(key);assert error==out['initial_bad'];assert score(src['key'])==0
        for t,record in enumerate(out['history']):
            assert record['step']==t and record['key']==key and record['bad']==error and len(record['scores'])==3403
            best=error;move=None
            for q,(a,b)in enumerate(itertools.combinations(range(83),2)):
                # Every endpoint neighbor is independently replayed; all observed paths
                # in this experiment terminate in their first scan.
                key[a],key[b]=key[b],key[a];value=score(key);key[a],key[b]=key[b],key[a];count+=1
                assert value==record['scores'][q]
                if value<best:best=value;move=[a,b]
            assert record['best']==best and record['move']==move
            if move is None:assert t==len(out['history'])-1 and out['stop']=='LOCAL_MINIMUM'
            else:
                a,b=move;key[a],key[b]=key[b],key[a];error=best
        assert key==out['key']and error==out['bad']
        replay=literal(src['rows'],key,[83,33,8,41],[0]*41);assert out['heads']==replay['heads']and out['exact_key']==(key==src['key'])and out['exact_heads']==(out['heads']==src['words'])
        assert out['true_root_positions']==sum(x==y for x,y in zip(key,src['key']))
        outcomes.append(dict(case=i,initial_bad=out['initial_bad'],final_bad=out['bad'],scans=len(out['history']),stop=out['stop'],seconds=out['seconds'],root_matches=out['true_root_positions']))
    audit=dict(status='PASS',neighbors_independently_replayed=count,outcomes=outcomes,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-begin)
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
