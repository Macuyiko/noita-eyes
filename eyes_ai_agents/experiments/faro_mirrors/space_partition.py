"""Test exact, exclusive separator sets and finite visible trigram predicates."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from pysat.solvers import Cadical195
from fixed_marker_sources import source


def rules():
    digits = [(c//25,(c//5)%5,c%5) for c in range(83)]
    features = {f'axis{i}':[x[i] for x in digits] for i in range(3)}
    features['equality'] = [tuple(x.index(v) for v in x) for x in digits]
    for k in range(5):
        features[f'count{k}'] = [x.count(k) for x in digits]
    masks = {}
    for name,cats in features.items():
        keys = sorted(set(cats))
        for size in range(1,len(keys)):
            for values in combinations(keys,size):
                group = frozenset(i for i,v in enumerate(cats) if v in values)
                masks.setdefault(group,(name,str(values)))
    return masks


def longest(rows,group):
    worst = 0
    for row in rows:
        recent = -1
        for t,c in enumerate(row):
            if c in group:
                if t==recent+1 and recent>=0:
                    return None
                worst = max(worst,t-recent-1)
                recent = t
        worst = max(worst,len(row)-recent-1)
    return worst


def exact(rows,cap):
    edges = {tuple(sorted((a,b))) for r in rows for a,b in zip(r,r[1:])}
    windows = {tuple(sorted(set(r[i:i+cap+1]))) for r in rows for i in range(len(r)-cap)}
    clauses = [[-a-1,-b-1] for a,b in sorted(edges)]+[[c+1 for c in w] for w in sorted(windows)]
    with Cadical195(bootstrap_with=clauses) as sat:
        ok = sat.solve()
        if not ok:
            return None
        group = {c for c in range(83) if c+1 in sat.get_model()}
        assert longest(rows,group)<=cap
        return sorted(group)


def optimal(rows):
    lo,hi = -1,max(map(len,rows))
    while hi-lo>1:
        mid = (lo+hi)//2
        if exact(rows,mid) is None:
            lo = mid
        else:
            hi = mid
    return hi,exact(rows,hi)


if __name__ == '__main__':
    panels = list(json.loads(source.read_bytes())['full'].values())
    masks = rules()
    rng = random.Random(1943)
    for _ in range(20):
        sample = [[rng.randrange(6) for _ in range(12)] for _ in range(3)]
        brute = [v for k in range(64) if (v:=longest(sample,{i for i in range(6) if k>>i&1})) is not None]
        assert optimal(sample)[0]==min(brute)
    results = {}
    for start in (0,1):
        rows = [r[start:] for r in panels]
        opt,group = optimal(rows)
        eight,pred = optimal(rows[:8])
        target = [(v,desc,sorted(g)) for g,desc in masks.items() if (v:=longest(rows,g)) is not None]
        best = min(v for v,_,_ in target)
        null = []
        for _ in range(255):
            perm = rng.sample(range(83),83)
            relabeled = [[perm[c] for c in row] for row in rows]
            possible = [v for g in masks if (v:=longest(relabeled,g)) is not None]
            null.append(min(possible,default=max(map(len,rows))))
        results[start] = dict(optimum=opt,pool=group,eight=eight,frozen_e5=longest(rows[8:],pred),
            eight_pool=pred,visual=best,best=[entry for entry in target if entry[0]==best],
            rule_count=len(masks),null_minima=null,null_as_good=sum(v<=best for v in null))
        print(start,opt,eight,results[start]['frozen_e5'],best,results[start]['best'],results[start]['null_as_good'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='all nine raw0:end or raw1:end; no cross-panel joins; E5 preexposed; 255 global relabelings',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
