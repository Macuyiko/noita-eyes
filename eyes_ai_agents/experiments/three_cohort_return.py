"""Three successive head cohorts in balanced, guarded read-then-permute rows.

For three iid uniform class choices, carry the entire chosen h-head bank
forward at each step. Adjacent cohorts are disjoint by the guard. The
expected overlap of oldest and newest is h*K*p2/m, by undoing the newest
permutation and averaging its class uniformly. The middle and oldest cohorts
contain h*K*p2 and h*K*p3 readable slots in expectation. The newest has
none. Inclusion-exclusion now gives the identity asserted in profile().
At minimum p2 with 2h >= R, every ordered pair of the newest two banks
already covers all R reserve slots. The uncovered term vanishes for every
such key, regardless of all row choices.
"""
from fractions import Fraction
from pathlib import Path
import hashlib
import itertools
import json

import numpy as np
from class_return_capacity import ROOT, build


def profile(rows,cls):
    k=len(cls)
    m=len(rows)
    h=k//m
    r=len(rows[0])-k
    assert all(cls.count(i)==h for i in range(m))
    banks=[{j for j,c in enumerate(cls) if c==i} for i in range(m)]
    head=set(range(k))
    reserve=set(range(k,k+r))
    emit=[{perm[x] for x in bank} for perm,bank in zip(rows,banks)]
    assert all(s<=reserve for s in emit)
    two=three=uncovered=0
    for a,b,c in itertools.product(range(m),repeat=3):
        oldest={rows[c][rows[b][x]] for x in emit[a]}
        middle={rows[c][x] for x in emit[b]}
        newest=emit[c]
        assert not (oldest&middle or middle&newest)
        two+=len(middle&head)
        three+=len(oldest&head)
        uncovered+=len(reserve-(oldest|middle|newest))
    den=m**3*h*k
    p2,p3=Fraction(two,den),Fraction(three,den)
    assert p3+(1+Fraction(1,m))*p2==Fraction(3*h-r,h*k)+Fraction(uncovered,den)
    if 2*h>=r and p2==Fraction(2*h-r,h*k):
        assert uncovered==0
    return p2,p3


def tiny():
    cases=0
    for n,k,m in [(4,2,2),(4,3,3),(5,2,1),(6,4,2)]:
        cls=[j for j in range(m) for _ in range(k//m)]
        options=[[p for p in itertools.permutations(range(n)) if all(p[x]>=k for x in range(k) if cls[x]==c)] for c in range(m)]
        for rows in itertools.product(*options):
            # Independently count actual input words, including the final read.
            counts=[0,0]
            for x,y in itertools.product(range(k),repeat=2):
                v=rows[cls[y]][rows[cls[x]][x]]
                counts[0]+=int(v<k)
                counts[1]+=sum(rows[cls[z]][v]<k for z in range(k))
            assert profile(rows,cls)==(Fraction(counts[0],k**3),Fraction(counts[1],k**4))
            cases+=1
    return cases


def simulation(data,tied,rng,rows,cls,budget):
    panels=list(data)
    observed=[data[p][1:] for p in panels]
    ids=[]
    next_id=0
    for row in observed:
        ids.append(np.arange(next_id,next_id+len(row)))
        next_id+=len(row)
    parent=list(range(next_id))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    if tied:
        for a,b in itertools.combinations(range(len(panels)),2):
            n=min(len(observed[a]),len(observed[b]))
            for same,g in itertools.groupby(range(n),key=lambda t:observed[a][t]==observed[b][t]):
                block=list(g)
                if same and (len(block)>=4 or block[0]==0):
                    for t in block:
                        parent[root(ids[a][t])]=root(ids[b][t])
    _,compact=np.unique([root(i) for i in range(next_id)],return_inverse=True)
    events=[sum(sum(x==y for x,y in zip(r,r[lag:])) for r in observed) for lag in (2,3)]
    aggregate=np.zeros((3,),int)
    sums=np.zeros(2,int)
    for first in range(0,budget,256):
        size=min(256,budget-first)
        letters=rng.integers(0,len(cls),size=(size,int(compact.max())+1),dtype=np.uint8)
        count=np.zeros((size,2),int)
        for block in ids:
            v=letters[:,compact[block]]
            card=rows[cls[v[:,:-2]],v[:,:-2]]
            card=rows[cls[v[:,1:-1]],card]
            count[:,0]+=(card==v[:,2:]).sum(axis=1)
            card=rows[cls[v[:,2:-1]],card[:,:-1]]
            count[:,1]+=(card==v[:,3:]).sum(axis=1)
        ok=count<=events
        aggregate+=np.array([*ok.sum(axis=0),ok.all(axis=1).sum()])
        sums+=count.sum(axis=0)
    return dict(trials=budget,distinct_input_draws=int(compact.max())+1,low_counts=aggregate.tolist(),
                mean=(sums/budget).tolist(),observed=events)


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    sizes=[20]*3
    rows,cls=build(83,sizes)
    probabilities=profile(rows,cls)
    cases=tiny()
    rng=np.random.default_rng(1403)
    sims={str(tied):simulation(data,tied,rng,np.array(rows),np.array(cls),32768) for tied in [False,True]}
    # Keep every symbol equiprobable, change only the dependence between
    # successive inputs. Uniform random phase on this cycle is stationary.
    for attempt in range(1000):
        cycle=rng.permutation(60).tolist()
        hits=[0,0]
        for i,x in enumerate(cycle):
            pos=rows[cls[x]][x]
            for gap in (2,3):
                following=cycle[(i+gap-1)%60]
                pos=rows[cls[following]][pos]
                hits[gap-2]+=int(pos==cycle[(i+gap)%60])
        if hits==[0,0]:
            break
    assert hits==[0,0]
    print(cases,probabilities,sims)
    source=Path(__file__).resolve()
    result=dict(zero_return_uniform_marginal_cycle=cycle,tiny_keys=cases,probabilities=list(map(str,probabilities)),seed=1403,results=sims,
                coords='within raw[1:end) of all nine panels; exposed',key_sha256=hashlib.sha256(json.dumps([cls,rows]).encode()).hexdigest(),
                hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,source,source.with_name('class_return_capacity.py')]})
    source.with_suffix('.json').write_text(json.dumps(result))
