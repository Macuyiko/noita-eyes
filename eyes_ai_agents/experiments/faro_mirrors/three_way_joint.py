"""Condition the three-way opening on a minimum E1/W1 entire stutter."""
import hashlib
import itertools
import json
from pathlib import Path
from stutter_key import paths, ROOT


def swap(x,pair):
    if pair is None:
        return x
    a,b=pair
    return b if x==a else a if x==b else x


def extension(a,b,c,trail,n):
    switches={i:(x,y) for i,x,y in trail}
    inverse=list(range(n))
    wh=[]
    updates=[]
    for t,x in enumerate(b):
        wh.append(inverse[x])
        pair=switches.get(t)
        u=None if pair is None else tuple(inverse[i] for i in pair)
        updates.append(u)
        if pair:
            i,j=pair
            inverse[i],inverse[j]=inverse[j],inverse[i]
    def visit(t,tail):
        x,y,z=a[t],wh[t],tail[0]
        cost=(x!=y)+(x!=z)+(y!=z)
        if len(tail)==1:
            return cost
        u=updates[t]
        opts=[]
        if u is None or z!=y:
            opts.append(None)   # E2 in E1's class
        if z!=x and (u is not None or z!=y):
            if u:
                opts.append(u)  # E2 in W1's class
            else:
                # Only E2 changes class, so its relative swap is free.
                opts.append(None)  # endpoints can miss the remaining E2 reads
                opts.extend({tuple(sorted((i,j))) for i in tail[1:] for j in range(n) if i!=j})
        return cost+min(visit(t+1,tuple(swap(v,p) for v in tail[1:])) for p in opts)
    return visit(0,tuple(c))


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    a,b,c=[rows[p][25:29] for p in ('E1','W1','E2')]
    trails=list(paths(rows['E1'][1:50],rows['W1'][1:50],83,4))
    costs=[extension(a,b,c,[(t-24,x,y) for t,x,y in trail],83) for trail in trails]
    counts={k:costs.count(k) for k in sorted(set(costs))}
    print(counts)
    output=dict(counts=counts,relaxed_trails=len(trails),optimal_fork_sets=sorted({tuple(t+1 for t,x,y in tr)
                for tr,v in zip(trails,costs) if v==min(costs)}),
                coords='sum of pairwise differences on raw25:29 conditional on four E1/W1 raw1:50',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,Path(__file__),Path(__file__).with_name('stutter_key.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
