"""Identify which sixtieth cells close the last legal first-marker branch."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
from hashlib import sha256
from pathlib import Path
from word_reset_guard_split import body,trial
from word_reset_guard import solve
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'word_reset_guard.py',here/'word_reset_guard_split.py',Path(__file__)]
cases=[(j,c) for j in range(1,7) for c in sorted({w[j] for w in body})]
def check(task):
    (j,c),indices=task
    pins=[(i,x,False) for i in range(1,j) for x in {w[i] for w in body}]+[(j,c,True)]
    result=solve([w[:59+(i in indices)] for i,w in enumerate(body)],83,150000,pins)
    return list(indices),result['status']
if __name__=="__main__":
    with ProcessPoolExecutor(8) as pool:
        initial=dict(pool.map(trial,[(j,c,59,140000) for j,c in cases]))
        open_cases=[k for k,v in initial.items() if v['status'] is not False]
        assert len(open_cases)==1 and initial[open_cases[0]]['status'] is True
        k=open_cases[0];cert=list(range(9));deletions=[]
        singles=list(pool.map(check,[(k,[i]) for i in cert]))
        if any(s is False for _,s in singles):cert=next(ix for ix,s in singles if s is False)
        else:
            for i in range(9):
                subset=[x for x in cert if x!=i]
                _,ok=check((k,subset));deletions.append((subset,ok))
                if ok is False:cert=subset
        print(k,singles,cert,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(unique_first=k,status59={str(k):v['status'] for k,v in initial.items()},singles=singles,subset=cert,deletion_attempts=deletions,coords='All nine raw[1,60) plus raw60 only for stated zero-based panel IDs, original corpus order.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
