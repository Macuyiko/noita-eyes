"""Construct a common endpoint and incompatible loops in alternating edge dictionaries."""
from collections import defaultdict
from itertools import combinations,pairwise
import hashlib
import json
from pathlib import Path
import random
from triangle_walk_cuts import ROOT,charts


def find_star(rows):
    adj=defaultdict(set)
    for row in rows:
        for a,b in pairwise(row):
            adj[a].add(b)
            adj[b].add(a)
    joins={a:set(n) for a,n in adj.items()}
    proofs={}
    for a,b in combinations(sorted(adj),2):
        if a//83!=b//83:
            continue
        common=sorted(adj[a]&adj[b])
        if len(common)>=5:
            joins[a].add(b); joins[b].add(a)
            proofs[a,b]=common[:5]
    # Four distinct pairwise-intersecting edges in one dictionary share a vertex.
    for a in sorted(joins):
        for others in combinations(sorted(b for b in joins[a] if b>a and a//83==b//83),3):
            if any(v not in joins[u] for u,v in combinations(others,2)):
                continue
            seed=[a,*others]
            star=set(seed)
            stages=[]
            while True:
                growth={}
                for c in sorted(joins.keys()-star):
                    for side in (0,1):
                        hits=sorted(x for x in joins[c]&star if x//83==side)
                        if len(hits)>=3:
                            growth[c]=hits[:3]
                            break
                if not growth:
                    break
                stages.append(growth)
                star.update(growth)
            loops={}
            for p,row in enumerate(rows):
                for i,(x,c,y) in enumerate(zip(row,row[1:],row[2:])):
                    if {x,c,y}<=star:
                        loops.setdefault(c,[]).append((p,i+1,x,y))
            forced={c:w for c,w in loops.items() if not set.intersection(*({x,y} for _,_,x,y in w))}
            for c,b in combinations(sorted(forced),2):
                if c//83==b//83:
                    return dict(seed=seed,star_size=len(star),forced_loop_count=len(forced),stages=stages,
                                intersections={f'{u},{v}':w for (u,v),w in proofs.items()},
                                conflict={k:forced[k] for k in (c,b)})
    return None


def run():
    src=ROOT/'data/corpus.json'
    d=json.loads(src.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    rng=random.Random(1418)
    for n in (5,8,11):
        codes=[{},{}];rows=[]
        for _ in range(9):
            vs=rng.choices(range(n),k=116);r=[]
            for i,edge in enumerate(pairwise(vs)):
                table=codes[i%2];r.append(table.setdefault(tuple(sorted(edge)),len(table))+83*(i%2))
            rows.append(r)
        assert find_star(rows) is None
    target=[find_star(charts(d,i)) for i in (0,1)]
    assert all(target)
    path=Path(__file__).with_name('short_lag_resync_audit')/'controls.json'
    controls=[find_star(charts(c['full'],0)) is not None for c in json.loads(path.read_bytes())]
    return dict(cases=target,panels=list(d),coords='raw, body; conflict positions are relative to supplied slice; IDs=value+83*(raw index modulo 2)',
                controls=controls,plants=3,hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                for f in (src,path,Path(__file__),Path(__file__).with_name('triangle_walk_cuts.py'))})


if __name__=='__main__':
    report=run()
    print([(v['seed'],v['star_size'],v['forced_loop_count'],list(v['conflict'])) for v in report['cases']],sum(report['controls']))
    Path(__file__).with_suffix('.json').write_text(json.dumps(report))
