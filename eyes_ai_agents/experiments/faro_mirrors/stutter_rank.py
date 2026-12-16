"""Unrestricted-switch lower bound and constructive relaxed paths."""
import itertools
import json
import hashlib
import random
from pathlib import Path
from stutter_swaps import ROOT


def rank(a,b):
    parent={}
    def root(x):
        while x in parent:
            x=parent[x]
        return x
    value=0
    for x,y in zip(a,b):
        x,y=root(x),root(y)
        if x!=y:
            parent[x]=y
            value+=1
    return value


def witness(a,b,perm,budget):
    mapped=[perm[x] for x in a]
    bound=(rank(mapped,b)+1)//2
    if bound>budget:
        return None
    i=next((j for j,(x,y) in enumerate(zip(mapped,b)) if x!=y),len(a))
    if i==len(a):
        return []
    if not budget:
        return None
    # Deliberately restricted constructive search. A failure here has no
    # exclusion meaning; the separate rank argument supplies the lower bound.
    options=list(dict.fromkeys(tuple(sorted((x,y))) for x,y in zip(mapped[i+1:],b[i+1:]) if x!=y))
    for move in [*options,None]:
        updated=perm
        if move:
            u,v=move
            updated=[v if x==u else u if x==v else x for x in perm]
        trail=witness(a[i+1:],b[i+1:],updated,budget-1)
        if trail is not None:
            return [(i,move)]+[(t+i+1,m) for t,m in trail]
    return None


def audit(a,b,n,origin):
    r=rank(a,b)
    lb=(r+1)//2
    for budget in range(lb,lb+3):
        trail=witness(a,b,list(range(n)),budget)
        if trail is not None:
            break
    if trail is not None:
        moves=dict(trail)
        perm=list(range(n))
        for t,(x,y) in enumerate(zip(a,b)):
            assert (perm[x]!=y)==(t in moves)
            if moves.get(t):
                u,v=moves[t]
                perm=[v if z==u else u if z==v else z for z in perm]
        assert r<=len(trail)+sum(bool(m) for _,m in trail)
    return dict(rank=r,lower=lb,trail=[(t+origin,m) for t,m in trail] if trail is not None else None)


def check():
    rng=random.Random(1371)
    for _ in range(100):
        n=7
        perm=list(range(n))
        a,b=[],[]
        misses=swaps=0
        for _ in range(25):
            x=rng.randrange(n)
            y=rng.choice([perm[x],perm[x],rng.randrange(n)])
            a.append(x)
            b.append(y)
            if perm[x]!=y:
                misses+=1
                if rng.randrange(2):
                    i,j=rng.sample(range(n),2)
                    perm[i],perm[j]=perm[j],perm[i]
                    swaps+=1
            assert rank(a,b)<=misses+swaps


if __name__=='__main__':
    check()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_text())['full']
    reports={}
    for p,q,end in [('E1','W1',50),('E4','E5',43)]:
        for start in (0,1):
            r=audit(rows[p][start:end],rows[q][start:end],83,start)
            reports[f'{p}/{q} [{start},{end})']=r
            print(p,q,start,r)
    output=dict(reports=reports,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,Path(__file__),Path(__file__).with_name('stutter_swaps.py'))},
                coords='zero-based raw, half-open. Each move acts after its read.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
