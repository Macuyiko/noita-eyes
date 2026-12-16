"""Find the first failing prefix and check every disjoint first-marker case independently."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
from word_reset_guard_split import body,trial
from word_reset_guard_paths import solve as path_solve
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'word_reset_guard.py',here/'word_reset_guard_split.py',here/'word_reset_guard_paths.py',Path(__file__)]
def independent(job):
    j,c,h=job
    pins=[(i,x,False) for i in range(1,j) for x in {w[i] for w in body}]+[(j,c,True)]
    return (j,c),path_solve([w[:h] for w in body],120000,pins)

if __name__=="__main__":
    cols=[{w[t] for w in body} for t in range(8)]
    clash=next(i for i in range(1,8) if cols[i-1]&cols[i])
    cases=[(j,c) for j in range(1,clash) for c in sorted(cols[j])]
    lo,hi=48,80
    trace={};witness=None
    with ProcessPoolExecutor(8) as pool:
        while hi-lo>1:
            h=(lo+hi)//2
            results=dict(pool.map(trial,[(j,c,h,140000) for j,c in cases]))
            counts=[sum(v['status'] is s for v in results.values()) for s in (True,False,None)]
            trace[h]=counts
            print(h,counts,flush=True)
            if counts[0]:
                lo=h;witness=next(v for v in results.values() if v['status'] is True)
            elif not counts[2]:hi=h
            else:break
        verify=dict(pool.map(independent,[(j,c,hi) for j,c in cases]))
        print('independent',hi,[v['status'] for v in verify.values()],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(lower=lo,upper=hi,witness=witness,counts=trace,independent={str(k):v for k,v in verify.items()},coords='Raw1 body horizon counts, all nine rows. Earliest separator cases as in word_reset_guard_split. Positive witnesses only claim this free finite position alphabet relaxation.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
