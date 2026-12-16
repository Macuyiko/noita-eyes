"""Conditional short-return counts with explicitly shared plaintext windows."""
import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from class_return_capacity import ROOT,build
from three_cohort_return import profile

BRIDGES=[
    (23,[('W2',12),('W3',17),('E3',18)]),
    (4,[('E1',42),('W1',42),('E1',70),('W1',72),('E2',47),('E2',82)]),
    (32,[('E2',39),('E2',74)]),
    (28,[('W1',29),('E2',34)]),
    (34,[('E4',68),('W4',71)]),
    (28,[('E3',63),('E4',72),('W4',75),('E5',73)]),
    (23,[('E3',86),('W1',55)])]


def template(data):
    cells=[(p,i) for p,s in data.items() for i in range(1,len(s))]
    parent={k:k for k in cells}
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    def join(a,b):
        parent[root(a)]=root(b)
    for a,b in itertools.combinations(data,2):
        for same,indices in itertools.groupby(range(1,min(len(data[a]),len(data[b]))),key=lambda i:data[a][i]==data[b][i]):
            group=list(indices)
            if same and (len(group)>=4 or group[0]==1):
                for i in group:
                    join((a,i),(b,i))
    for n,starts in BRIDGES:
        def pattern(start):
            p,i=start
            row=data[p][i:i+n]
            return [row.index(c) for c in row]
        assert all(pattern(s)==pattern(starts[0]) for s in starts)
        for p,i in starts[1:]:
            q,j=starts[0]
            for d in range(n):
                join((p,i+d),(q,j+d))
    ids={r:i for i,r in enumerate(sorted({root(k) for k in cells}))}
    return {p:np.array([ids[root((p,i))] for i in range(1,len(s))]) for p,s in data.items()}


def windows(data,ids,lag):
    groups=defaultdict(list)
    for p,row in ids.items():
        for i in range(len(row)-lag):
            groups[tuple(row[i:i+lag+1])].append(data[p][1+i]==data[p][1+i+lag])
    assert all(len(set(v))==1 for v in groups.values())
    return dict(unique=len(groups),positive=sum(v[0] for v in groups.values()),
                multiplicities=sorted(len(v) for v in groups.values() if v[0]))


def given(key,cls,n,size,rng):
    # Uniform on satisfying n-letter words: choose the first n-1 uniformly.
    # A readable final position has exactly one legal final letter.
    batches=[]
    remaining=size
    while remaining:
        v=rng.integers(0,len(cls),size=(2*remaining+16,n-1))
        pos=v[:,0]
        for c in v.T:
            pos=key[cls[c],pos]
        ok=pos<len(cls)
        batch=np.column_stack((v[ok],pos[ok]))[:remaining]
        batches.append(batch)
        remaining-=len(batch)
    return np.concatenate(batches)


def sim(data,ids,key,cls,rng,budget,fixed=True):
    groups=[ids['W2'][20:23],ids['E1'][41:45]]
    assert len(set(np.concatenate(groups)))==7
    counts=np.zeros(5,int)
    sums=np.zeros(3,int)
    total=max(max(v) for v in ids.values())+1
    target=np.array([sum(sum(a==b for a,b in zip(v[1:],v[1+lag:])) for v in data.values()) for lag in (2,3,4)])
    representatives=[]
    for lag,minimum in [(2,3),(3,7)]:
        occurrences=defaultdict(list)
        for p,idx in ids.items():
            for t in range(len(idx)-lag):
                occurrences[tuple(idx[t:t+lag+1])].append((p,t))
        loc=[v[0] for v in occurrences.values() if len(v)>=minimum]
        representatives.append({p:[i for q,i in loc if q==p] for p in ids})
    eligible=0
    for _ in range(budget//256):
        latent=rng.integers(0,len(cls),size=(256,total),dtype=np.uint8)
        for g in (groups if fixed else []):
            latent[:,g]=given(key,cls,len(g),256,rng)
        hits=np.zeros((256,3),int)
        qualified=np.zeros((256,2),bool)
        for p,idx in ids.items():
            v=latent[:,idx]
            pos=key[cls[v],v]
            for gap in range(2,5):
                pos=key[cls[v[:,gap-1:]],pos[:,:-1]]
                eq=pos[:,:-1]==v[:,gap:]
                hits[:,gap-2]+=eq.sum(axis=1)
                if gap<=3:
                    qualified[:,gap-2]|=eq[:,representatives[gap-2][p]].any(axis=1)
        keep=qualified.all(axis=1)
        if fixed:
            assert keep.all()
        hits=hits[keep]
        eligible+=len(hits)
        small2,small3=(hits[:,:2]<=target[:2]).T
        large4=hits[:,2]>=target[2]
        counts+=np.array([small2.sum(),small3.sum(),large4.sum(),(small2&small3).sum(),(small2&small3&large4).sum()])
        sums+=hits.sum(axis=0)
    return dict(trials=budget,eligible=eligible,counts=counts.tolist(),mean=(sums/eligible).tolist(),
                key_sha256=hashlib.sha256(key.astype('uint8').tobytes()).hexdigest())


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    ids=template(data)
    stats={i:windows(data,ids,i) for i in (2,3,4)}
    rows,cls=build(83,[20]*3)
    base=np.array(rows)
    cls=np.array(cls)
    rng=np.random.default_rng(1404)
    runs=[]
    anywhere=[]
    alt_rng=np.random.default_rng(1404001)
    for i in range(9):
        key=base.copy()
        if i:
            # Shuffle destinations only within the original row's four blocks.
            for j,row in enumerate(key):
                for block in (np.flatnonzero(cls==j),np.flatnonzero(cls!=j),np.arange(60,63),np.arange(63,83)):
                    row[block]=rng.permutation(row[block])
        assert profile(key,cls.tolist())==profile(base,cls.tolist())
        runs.append(sim(data,ids,key,cls,rng,32768))
        anywhere.append(sim(data,ids,key,cls,alt_rng,32768,False))
    print([(r['eligible'],r['counts'][-2:]) for r in anywhere],flush=True)
    print(stats,flush=True)
    print([r['counts'] for r in runs],flush=True)
    me=Path(__file__).resolve()
    result=dict(stats=stats,bridges=BRIDGES,seed=1404,coords='zero-based header-inclusive raw, bodies [1:end); retrospective',
        latent_ids=max(map(max,ids.values())).item()+1,conditional_anchors=['W2[21:24)','E1[42:46)'],
        anywhere=anywhere,anywhere_seed=1404001,columns=['lag2<=5','lag3<=9','lag4>=26','both low','all three'],runs=runs,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me,me.with_name('class_return_capacity.py'),me.with_name('three_cohort_return.py')]})
    me.with_suffix('.json').write_text(json.dumps(result))
