"""Repeat-screen controls preserving named windows, literal runs and digrams."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from private_clock_binary_guard import masks,scan,times
HERE=Path(__file__).resolve().parent

def shuffle(row,locked,rng):
    out=row.copy()
    fixed=sorted(locked|{0,len(row)-1})
    for start,end in zip(fixed,fixed[1:]):
        graph=defaultdict(list)
        for t in range(start,end):graph[row[t]].append(row[t+1])
        for choices in graph.values():rng.shuffle(choices)
        stack=[row[start]];path=[]
        while stack:
            if graph[stack[-1]]:stack.append(graph[stack[-1]].pop())
            else:path.append(stack.pop())
        out[start:end+1]=path[::-1]
    assert all(row[t]==out[t] for t in locked)
    assert Counter(zip(row,row[1:]))==Counter(zip(out,out[1:]))
    return out

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    locked={p:{0,1,2} for p in data}
    for p,t,q,s,n in json.loads(prior.read_bytes())['registered']:
        locked[p].update(range(t,t+n));locked[q].update(range(s,s+n))
    for p,q in combinations(data,2):
        run=0
        for t,(a,b) in enumerate(zip(data[p],data[q])):
            run=run+1 if a==b else 0
            if run>=4:
                for k in (p,q):locked[k].update(range(t-3,t+1))
    seq=('E3','W3','E2','W4','E4','E5','W1','W2','E1')
    cases=[]
    for seed in range(17):
        rng=random.Random(167700+seed)
        d={p:shuffle(row,locked[p],rng) if seed else row for p,row in data.items()}
        ts=times([d[p] for p in seq])
        counts=[scan(n,np.array(list(masks(n))),ts)[0] for n in range(2,17)]
        six=scan(6,np.array([1]),ts)[2]
        same=(1,41) in six if len(six)<5 else all(any(all((sum((42 if (j+ph)%6==0 else 41) for j in range(t,s)))%83 not in (41,42) for t,s in row) for ph in range(6)) for row in ts)
        cases.append(dict(seed=seed,changed=sum(a!=b for p in d for a,b in zip(data[p],d[p])),counts=counts,named_six=bool(same),sha256=hashlib.sha256(json.dumps(d).encode()).hexdigest()))
    out=dict(cases=cases,locked={p:len(s) for p,s in locked.items()},scope='16 seeded Euler-trail shuffles of unlocked intervals. Selection budget identical at all primitive binary periods 2..16. Repeat-only counts; no physical fitting or significance estimate.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_clock_binary_guard.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print([(c['changed'],next((n for n,k in enumerate(c['counts'],2) if k),None),c['named_six']) for c in cases])
if __name__=='__main__':main()
