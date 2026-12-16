"""Lower bound on plaintext disagreements if only K card labels evade the common five-clock."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp

HERE=Path(__file__).resolve().parent


def optimum(edges,k):
    counts=Counter(tuple(sorted(edge)) for edge in edges)
    labels=sorted(set(x for edge in edges for x in edge))
    n=len(labels);m=len(counts)
    mat=np.zeros((1+2*m,n+m));mat[0,:n]=1
    for i,edge in enumerate(counts):
        for j,c in enumerate(edge):
            mat[1+2*i+j,n+i]=1;mat[1+2*i+j,labels.index(c)]=-1
    objective=np.array([0]*n+[-weight for weight in counts.values()])
    res=milp(objective,integrality=np.ones(n+m),bounds=Bounds(0,1),
             constraints=LinearConstraint(mat,-np.inf,[k]+[0]*2*m),options=dict(mip_rel_gap=0))
    assert res.success and abs(res.fun-res.mip_dual_bound)<1e-5
    chosen=sorted(c for c,val in zip(labels,res.x) if val>.5)
    missed=[i for i,edge in enumerate(edges) if not set(edge)<=set(chosen)]
    assert len(chosen)<=k and len(edges)-len(missed)==round(-res.fun)
    return dict(capacity=k,min_disagreements=len(missed),labels=chosen,exceptions=missed)


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    edges=[pair for n,a,b in [('W1',34,64),('E2',39,74)] for pair in zip(full[n][a:a+23],full[n][b:b+23])]
    assert all(x!=y for x,y in edges)
    rng=random.Random(1622)
    for k in range(1,8):
        pairs=[tuple(rng.sample(range(8),2)) for _ in range(15)]
        best=max(sum(set(p)<=set(s) for p in pairs) for s in combinations(range(8),k))
        assert optimum(pairs,k)['min_disagreements']==15-best
    rows=[optimum(edges,k) for k in (10,20,30,40,50,55,56,57)]
    print([(r['capacity'],r['min_disagreements']) for r in rows])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=rows,pairs=edges,
        coordinates='First 23 edges W1[34:57) vs [64:87); next 23 E2[39:62) vs [74:97).',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))

if __name__=='__main__':main()
