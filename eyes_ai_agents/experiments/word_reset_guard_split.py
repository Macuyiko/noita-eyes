"""Partition all guarded body starts by the first shared-clock separator event."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
from word_reset_guard import solve
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'word_reset_guard.py',Path(__file__)]
body=[w[1:] for w in json.loads(files[0].read_bytes())['full'].values()]
def trial(job):
    j,c,h,budget=job
    pins=[(i,x,False) for i in range(1,j) for x in {w[i] for w in body}]+[(j,c,True)]
    result=solve([w[:h] for w in body],83,budget,pins)
    return (j,c),result
if __name__=="__main__":
    col=[{w[i] for w in body} for i in range(8)]
    clash=next(i for i in range(1,len(col)) if col[i-1]&col[i])
    cases=[(j,c) for j in range(1,clash) for c in sorted(col[j])]
    out={};open_cases=cases
    with ProcessPoolExecutor(8) as pool:
        for h,budget in [(80,70000),(110,120000)]:
            if not open_cases:break
            runs=dict(pool.map(trial,[(j,c,h,budget) for j,c in open_cases]))
            out[h]={str(k):v for k,v in runs.items()}
            open_cases=[k for k,v in runs.items() if v['status'] is not False]
            print(h,'of',len(runs),'unexcluded',open_cases,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(first_clash_body=clash,shared=sorted(col[clash]&col[clash-1]),cases=cases,unexcluded=open_cases,results=out,coords='Raw1 bodies, j in case tuple is body-relative zero based. Before the first separator all panels at same age. At first adjacent-column symbol clash, preceding letter already forces that symbol unavailable for either kind of next read.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
