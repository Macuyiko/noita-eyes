"""Rational dual certificate for disjoint components, plus contiguous-offset geometry."""
from pathlib import Path
from fractions import Fraction
import json
from math import ceil,floor
import numpy as np
from scipy.optimize import linprog
HERE=Path(__file__).resolve().parent
records=json.loads((HERE/'groups.json').read_text())['groups']
results={}
for name in ('ordinary','external'):
    groups=records[name]
    a=np.zeros((len(groups),83))
    for i,g in enumerate(groups):
        a[i,g]=1
    # A component of length k saves 5-k slots against a five-card minimum.
    weights=np.array([5-len(g) for g in groups],dtype=float)
    def cert(weights):
        opt=linprog(np.ones(83),A_ub=-a,b_ub=-np.asarray(weights),bounds=(0,None),method='highs')
        assert opt.success
        yy=[max(0,ceil(t*100000-1e-8)) for t in opt.x]
        for g,w in zip(groups,weights):
            if sum(yy[v] for v in g)<int(w)*100000:
                yy[g[0]]+=int(w)*100000-sum(yy[v] for v in g)
        assert all(sum(yy[v] for v in g)>=int(w)*100000 for g,w in zip(groups,weights))
        return dict(denom=100000,weights=yy,bound=sum(yy)//100000)
    # Integer objectives 0..5 for each kind give explicit inequalities in (triples,quads).
    supports={}
    for t,q in [(1,0),(0,1),(1,1),(2,1),(3,1),(1,2),(4,1),(5,1)]:
        supports[f'{t},{q}']=cert([t if len(g)==3 else q for g in groups])
    best=(83+supports['2,1']['bound'])//5
    kept=[]
    for k in range(1,83):
        for d in range(1,83):
            # A removed outgoing edge at h ends a path. Next vertex starts a path.
            sizes=[]
            for h in range(k,83):
                j=(h+d)%83
                size=1
                while j<k:
                    size+=1
                    j=(j+d)%83
                sizes.append(size)
            assert sum(sizes)==83 and len(sizes)==83-k
            if min(sizes)<3:
                continue
            if all(t*sizes.count(3)+q*sizes.count(4)<=supports[f'{t},{q}']['bound'] for t,q in [tuple(map(int,key.split(','))) for key in supports]):
                kept.append([k,d,sorted(sizes)])
    results[name]=dict(supports=supports,arbitrary_K_min=83-best,first_contiguous_k=min(v[0] for v in kept),survivors=kept)
    print(name,83-best,min(v[0] for v in kept),[(k,d) for k,d,_ in kept if k==kept[0][0]],{k:c['bound'] for k,c in supports.items()})
(HERE/'packing.json').write_text(json.dumps(results))

