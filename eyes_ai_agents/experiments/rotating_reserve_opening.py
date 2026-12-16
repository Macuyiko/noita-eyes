"""Common reads after different header classes on balanced swap banks plus reserve rotation."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT=Path(__file__).resolve().parents[1]


def row_for(j,partners,k,r):
    p=list(range(3*k+r))
    for i,g in enumerate(partners):
        a=j*k+i
        b=3*k+g
        p[a],p[b]=p[b],p[a]
    return [x if x<3*k else 3*k+(x-3*k+1)%r for x in p]


def fit(word,holes,k,r):
    partners=sorted(set(range(r))-set(holes))
    p=row_for(2,partners,k,r)
    starts=list(range(2*k,3*k+r))
    reads=[v if isinstance(v,set) else {v} for v in word]
    labels=sorted(set.union(*reads))
    cost=np.full((len(labels),len(starts)),10000)
    for j,x in enumerate(starts):
        h=x
        forbidden=set()
        for observed in reads:
            if h>=3*k:
                forbidden.update(observed)
            h=p[h]
        for i,c in enumerate(labels):
            if c not in forbidden:
                cost[i,j]=int(x>=3*k)
    a,b=linear_sum_assignment(cost)
    if len(a)!=len(labels) or any(cost[a,b]>=10000):
        return None,None
    return int(sum(cost[a,b])),{int(labels[i]):starts[j] for i,j in zip(a,b)}


def verify_plant():
    # Compare minimum cost with a direct injection search on a tiny 2-head bank.
    k,r=2,3
    for hole in range(r):
        partners=sorted(set(range(r))-{hole})
        p=row_for(2,partners,k,r)
        for word in itertools.product(range(3),repeat=4):
            labels=sorted(set(word))
            best=None
            for places in itertools.permutations(range(2*k,3*k+r),len(labels)):
                loc=dict(zip(labels,places))
                if all(advance(loc[c],p,t)<3*k for t,c in enumerate(word)):
                    count=sum(x>=3*k for x in places)
                    best=count if best is None else min(best,count)
            assert best==fit(word,[hole],k,r)[0]


def advance(x,p,t):
    for _ in range(t):
        x=p[x]
    return x


def key(word,headers,holes,pins,k=20,r=23):
    # The two different header banks may leave the same three reserve positions untouched.
    omit={(x-3*k-1)%r for x in pins.values() if x>=3*k}
    omit.update(sorted(set(range(r))-omit)[:r-k-len(omit)])
    parents=[sorted(set(range(r))-omit)]*2+[sorted(set(range(r))-set(holes))]
    rows=[row_for(j,ps,k,r) for j,ps in enumerate(parents)]
    root={rows[0].index(x):c for c,x in pins.items()}
    assert all(rows[0].index(x)==rows[1].index(x) for x in pins.values())
    for h,c in zip([0,k,1],headers):
        if c in root.values() or h in root:
            return None
        root[h]=c
    unused=iter(sorted(set(range(83))-set(root.values())))
    deck=[root[x] if x in root else next(unused) for x in range(83)]
    paths=[]
    for c in headers:
        state=np.argsort(deck)
        hs=[]
        for t,v in enumerate([c,*word]):
            h=int(state[v])
            assert h<3*k and (not t or h//k==2)
            hs.append(h)
            state=np.array(rows[h//k])[state]
        paths.append(hs)
    assert all(p[1:]==paths[0][1:] for p in paths)
    return dict(deck=deck,partners=parents,heads=paths)


if __name__=='__main__':
    verify_plant()
    corpus=ROOT/'data/corpus.json'
    data=json.loads(corpus.read_text())['full']
    layouts=[g for g in itertools.combinations(range(23),3)
             if g==min(tuple(sorted((v+i)%23 for v in g)) for i in range(23))]
    assert len(layouts)==77
    results={}
    for names,end in [(('E1','W1','E2'),25),(('E4','W4','E5'),21)]:
        word=data[names[0]][1:end]
        assert all(data[n][1:end]==word for n in names)
        counts=Counter()
        witness=None
        for holes in layouts:
            m,pins=fit(word,holes,20,23)
            counts[str(m)]+=1
            if m is not None and m<=3 and witness is None:
                witness=key(word,[data[n][0] for n in names],holes,pins)
        print(names,counts,bool(witness))
        results[names[0]]=dict(counts=dict(counts),witness=witness)
    combined=[{data['E1'][t],data['E4'][t]} for t in range(1,21)]
    prefix={}
    for end in range(1,21):
        counts=Counter(str(fit(combined[:end],g,20,23)[0]) for g in layouts)
        prefix[end]=dict(counts)
        if not any(k!='None' and int(k)<=3 for k in counts):
            break
    print('joint first failed prefix',end,'previous',prefix.get(end-1),prefix[end])
    results['joint_prefix']=prefix
    headers={r[0]:n for n,r in data.items()}
    assert {r[1] for r in data.values()}=={66}
    results['foreign_headers']={n:[(t,data[n][t],headers[data[n][t]]) for t in range(1,end)
                                     if data[n][t] in headers] for n,end in [('E1',25),('E4',21)]}
    assert results['foreign_headers']['E4']==[(18,36,'E2')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coords='zero-based header-inclusive, raw0 common reset, fit raw1:25 or raw1:21 individually',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [corpus,Path(__file__)]})))
