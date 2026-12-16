"""Exact minimum cross-group alignments for arbitrary groups of at most four labels."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from functools import lru_cache
import random
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

ROOT=Path(__file__).resolve().parents[1]
WINDOWS={'H1':('E2',40,'E2',75,31),'H3':('E4',69,'W4',72,33),'H5':('W1',30,'E2',35,27)}


def optimize(edges,capacity=4):
    weights=Counter(tuple(sorted(edge)) for edge in edges if edge[0]!=edge[1])
    vertices=sorted(set(itertools.chain.from_iterable(weights)))
    neighbors={u:set() for u in vertices}
    for u,v in weights:
        neighbors[u].add(v)
        neighbors[v].add(u)
    layer={frozenset([u]) for u in vertices}
    groups=[]
    for _ in range(capacity-1):
        layer={g|{v} for g in layer for u in g for v in neighbors[u]-g}
        groups.extend(sorted(tuple(sorted(g)) for g in layer))
    scores=[sum(weights[e] for e in itertools.combinations(g,2)) for g in groups]
    a=csc_matrix([[v in g for g in groups] for v in vertices],dtype=float)
    result=milp(-np.array(scores),integrality=np.ones(len(groups)),bounds=Bounds(0,1),
                constraints=LinearConstraint(a,0,1),options={'mip_rel_gap':0.0})
    assert result.status==0 and result.mip_gap<1e-8
    chosen=[g for g,x in zip(groups,result.x) if x>0.5]
    assert sum(len(g) for g in chosen)==len(set(itertools.chain.from_iterable(chosen)))
    kept=sum(sum(weights[e] for e in itertools.combinations(g,2)) for g in chosen)
    assert kept==round(-result.fun)
    return dict(minimum_cut=sum(weights.values())-kept,groups=chosen)


def checks():
    rng=random.Random(1395)
    for _ in range(20):
        edges=[tuple(rng.sample(range(7),2)) for _ in range(15)]
        @lru_cache(None)
        def brute(vs):
            if not vs:
                return 0
            best=0
            for k in range(min(4,len(vs))):
                for others in itertools.combinations(vs[1:],k):
                    g={vs[0],*others}
                    score=sum(a in g and b in g for a,b in edges)
                    best=max(best,score+brute(tuple(v for v in vs if v not in g)))
            return best
        assert optimize(edges)['minimum_cut']==len(edges)-brute(tuple(range(7)))


if __name__=='__main__':
    checks()
    corpus=ROOT/'data/corpus.json'
    data=json.loads(corpus.read_text())['full']
    byname={k:list(zip(data[p][t:t+l],data[q][u:u+l])) for k,(p,t,q,u,l) in WINDOWS.items()}
    results={}
    for count in range(1,4):
        for names in itertools.combinations(WINDOWS,count):
            edges=[e for n in names for e in byname[n]]
            r=optimize(edges)
            components=[{i} for i in range(83)]
            for a,b in edges:
                joined=components[a]|components[b]
                for c in joined:
                    components[c]=joined
            r['largest_for_exact_ties']=sorted(max(components,key=len))
            if count>=2 and 'H5' in names:
                constrained=optimize(edges+byname['H5']*100)
                r['minimum_cut_with_H5_intact']=constrained['minimum_cut']
                assert constrained['minimum_cut']<=len(edges)-len(byname['H5'])
            results['+'.join(names)]=r
            print(names,r['minimum_cut'],len(r['largest_for_exact_ties']),r.get('minimum_cut_with_H5_intact'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,windows=WINDOWS,
        coordinates='raw zero-based header-inclusive; tuple ends with aligned length; each offset counted once per window',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,Path(__file__)]})))
