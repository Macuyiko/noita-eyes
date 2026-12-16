"""Independent graph traversal and exhaustive three-step physical controls."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
data=json.loads((HERE.parents[1]/'data/corpus.json').read_text())['full']
result=json.loads((HERE/'audit.json').read_text())

def components(a,b):
    adj={}
    for x,y in zip(a,b,strict=True):
        adj.setdefault(x,set()).add(y)
        adj.setdefault(y,set()).add(x)
    todo=set(adj)
    groups=[]
    while todo:
        size=1
        stack=[todo.pop()]
        while stack:
            x=stack.pop()
            for y in adj[x]&todo:
                todo.remove(y)
                stack.append(y)
                size+=1
        groups.append(size)
    return [s for s in groups if s>1]

def graph_rank(a,b):
    return sum(s-1 for s in components(a,b))

def closed(groups):
    return sum((s+1)//3 for s in groups)-sum(s%3==2 for s in groups)//2

def exact(groups):
    # Enumerate all partitions of the nontrivial observed components.
    if not groups:
        return 0
    first,*rest=groups
    best=sum(groups)
    for flags in itertools.product(range(2),repeat=len(rest)):
        total=first+sum(v*f for v,f in zip(rest,flags))
        remaining=[v for v,f in zip(rest,flags) if not f]
        best=min(best,(total+1)//3+exact(remaining))
    return best

def encrypt(heads,n,d,s):
    # Track physical position of each identity, independently of deck-array code.
    pos=list(range(n))
    out=[]
    for head in heads:
        out.append(pos.index(head))
        partner=(head+d)%n
        pos=[((partner if z==head else head if z==partner else z)+s)%n for z in pos]
    return out

cases=0
for d,s in itertools.product(range(1,5),range(5)):
    words=list(itertools.product(range(3),repeat=3))
    values=[encrypt(w,5,d,s) for w in words]
    for i,u in enumerate(words):
        for j,v in enumerate(words):
            assert closed(components(values[i],values[j]))<=sum(x!=y for x,y in zip(u,v))
            cases+=1
for x,y in itertools.combinations(data,2):
    n=min(len(data[x]),len(data[y]))
    a,b=data[x][:n],data[y][:n]
    saved=result['pairs'][x+'_'+y]
    forest=saved['forest']
    assert all((a[t],b[t])==(i,j) for t,i,j in forest)
    assert graph_rank(a,b)==len(forest)==graph_rank([e[1] for e in forest],[e[2] for e in forest])
    assert saved['rank_bound']==closed(components(a,b))
    assert result['external_common'][x+'_'+y]==closed(components(a[1:],b[1:]))
rng=random.Random(1007)
for _ in range(200):
    groups=[rng.randrange(2,18) for _ in range(rng.randrange(1,8))]
    assert exact(groups)==closed(groups)
for _ in range(100):
    first,second=rng.sample(range(41),2)
    tail=[rng.randrange(41) for _ in range(100)]
    a,b=encrypt([first]+tail,83,33,8),encrypt([second]+tail,83,33,8)
    if graph_rank(a,b)==3:
        n=next(i for i in range(1,len(a)+1) if graph_rank(a[:i],b[:i])==3)
        break
else:
    raise AssertionError('no sharp example')
(HERE/'check.json').write_text(json.dumps(dict(physical_cases=cases,sharp=dict(n=83,D=33,S=8,K=41,identity_deck=True,first=[first,second],common_tail=tail[:n-1],outputs=[a[:n],b[:n]]), audit_sha256=hashlib.sha256((HERE/'audit.json').read_bytes()).hexdigest()),indent=2))

