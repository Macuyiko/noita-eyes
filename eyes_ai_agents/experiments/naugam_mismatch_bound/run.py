"""Shortest path over mismatch positions. A vertex -1 denotes the initial deck."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def optimize(a,b,common=True,anchors=True,forced=()):
    assert len(a)==len(b)
    n=len(a)
    best={-1:(0,[])}
    for prev in range(-1,n):
        if prev not in best:
            continue
        score,path=best[prev]
        forward,reverse={},{}
        for end in range(prev+1,n+1):
            # Run [prev+1,end) has one fixed label bijection.
            # If the initial deck is common its bijection is identity.
            allowed=True
            for edge in (prev,end):
                if edge in (-1,n):
                    continue
                x,y=a[edge],b[edge]
                if prev==-1 and common and x==y:
                    allowed=False
                if anchors and forward.get(x)==y:
                    allowed=False
            if allowed:
                cost=score+(end<n)
                if end not in best or cost<best[end][0]:
                    best[end]=(cost,path+([end] if end<n else []))
            if end==n or end in forced:
                break
            x,y=a[end],b[end]
            if ((prev==-1 and common and x!=y) or forward.get(x,y)!=y or reverse.get(y,x)!=x):
                break
            forward[x]=y
            reverse[y]=x
    return best[n]

def rank_bound(a,b):
    # A forest on ciphertext labels, created solely by the observed pairs.
    parent={}
    def find(x):
        while parent.setdefault(x,x)!=x:
            x=parent[x]
        return x
    forest=[]
    for t,(x,y) in enumerate(zip(a,b,strict=True)):
        u,v=find(x),find(y)
        if u!=v:
            parent[u]=v
            forest.append((t,x,y))
    sizes={}
    for x in list(parent):
        root=find(x)
        sizes[root]=sizes.get(root,0)+1
    groups=sorted(v for v in sizes.values() if v>1)
    cost=sum((v+1)//3 for v in groups)-sum(v%3==2 for v in groups)//2
    return cost,forest

def physical(key,heads,d,s):
    deck=list(key)
    out=[]
    for h in heads:
        out.append(deck[h])
        j=(h+d)%len(deck)
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    return out

def fresh(a,b):
    seen=set()
    forced=set()
    for i,(x,y) in enumerate(zip(a,b)):
        if x in seen or y in seen:
            break
        if x!=y:
            forced.add(i)
        seen.update([x,y])
    return forced

def oracle(a,b,common):
    # Enumerate every possible mismatch mask and every full relative map of a three-card deck.
    perms=list(itertools.permutations(range(3)))
    for count in range(len(a)+1):
        for diff in itertools.combinations(range(len(a)),count):
            ends=(-1,)+diff+(len(a),)
            for l,r in zip(ends,ends[1:]):
                possibilities=[(0,1,2)] if common and l==-1 else perms
                if not any(all(p[a[t]]==b[t] for t in range(l+1,r)) and
                           all(p[a[t]]!=b[t] for t in (l,r) if 0<=t<len(a)) for p in possibilities):
                    break
            else:
                return count
    return None

def main():
    rng=random.Random(1007)
    # With only 3 labels the DP can relax forced completion of a bijection.
    # Its lower bound must therefore be <= the exact finite-alphabet relaxation.
    for _ in range(500):
        a,b=[[rng.randrange(3) for _ in range(5)] for j in range(2)]
        for common in (False,True):
            ref=oracle(a,b,common)
            assert ref is not None and optimize(a,b,common)[0]<=ref
    strict=None
    for _ in range(2000):
        n=rng.randrange(3,14)
        d,s=rng.randrange(1,n),rng.randrange(n)
        k=rng.randrange(2,n+1)
        key=list(range(n))
        rng.shuffle(key)
        ha=[rng.randrange(k) for i in range(35)]
        hb=[h if rng.random()<.85 else rng.randrange(k) for h in ha]
        a,b=physical(key,ha,d,s),physical(key,hb,d,s)
        observed=sum(x!=y for x,y in zip(ha,hb))
        plain=optimize(a,b,True,False)[0]
        both=optimize(a,b,forced=fresh(a,b))[0]
        assert plain<=both<=observed and rank_bound(a,b)[0]<=observed
        if strict is None and optimize(a,b)[0]>plain:
            strict=dict(n=n,d=d,s=s,key=key,ha=ha,hb=hb,a=a,b=b,plain=plain,anchored=optimize(a,b)[0])
    assert strict
    corpus=ROOT/'data/corpus.json'
    data=json.loads(corpus.read_text())['full']
    assert sum(map(len,data.values()))==1036
    def record(a,b):
        forced=fresh(a,b)
        lower,mask=optimize(a,b,forced=forced)
        rank,forest=rank_bound(a,b)
        return dict(rank_bound=rank,forest=forest,length=len(a),literal_differences=sum(x!=y for x,y in zip(a,b)),
                    ordinary=optimize(a,b,True,False)[0],anchored=optimize(a,b)[0],fresh=len(forced),
                    combined=lower,relaxed_example=mask,free_entry=optimize(a,b,False)[0])
    pairs={}
    for x,y in itertools.combinations(data,2):
        n=min(len(data[x]),len(data[y]))
        pairs[x+'_'+y]=record(data[x][:n],data[y][:n])
    external={x+'_'+y:rank_bound(data[x][1:min(len(data[x]),len(data[y]))],data[y][1:min(len(data[x]),len(data[y]))])[0] for x,y in itertools.combinations(data,2)}
    prefix={str(n):record(data['E1'][:n],data['W1'][:n]) for n in (25,29,33,37,50,99)}
    report=dict(corpus_sha256=hashlib.sha256(corpus.read_bytes()).hexdigest(), source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),pairs=pairs,external_common=external,E1_W1_prefix=prefix,synthetic_example=strict)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2))
    print([(k,v['length'],v['fresh'],v['ordinary'],v['anchored'],v['combined']) for k,v in pairs.items()])
    print(prefix)
if __name__=='__main__':
    main()


