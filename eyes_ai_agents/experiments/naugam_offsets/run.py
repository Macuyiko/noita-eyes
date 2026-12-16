"""Necessary read-head domains for the swap-and-rotate model."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83


def edges(rows,start,gap):
    nodes=[(n,i) for n,r in rows.items() for i in range(start,len(r))]
    parent={u:u for u in nodes}
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    if gap:
        copies=(("E2",45),("E2",80),("W1",40),("W1",70))
        groups=[[(n,s+k+2*(n=="W1" and k>=gap)) for n,s in copies] for k in range(24)]
        groups.extend([[("W1",40+k),("W1",70+k)] for k in (gap,gap+1)])
        for a,*rest in groups:
            for b in rest:
                parent[root(b)]=root(a)
    index={}
    node={u:index.setdefault(root(u),len(index)) for u in nodes}
    arcs=[]
    for n,r in rows.items():
        last={}
        for i in range(start,len(r)):
            x=r[i]
            if x in last:
                j=last[x]
                arcs.append((node[n,j],node[n,i],i-j))
            last[x]=i
    return node,np.array(sorted(set(arcs),key=lambda e:(e[2],e[0],e[1])),dtype=np.int64)


@njit
def relation(p,d,s,k,max_lag):
    f=np.zeros((max_lag+1,k),np.uint64)
    b=f.copy()
    for start in range(k):
        reachable=np.zeros(p,np.bool_)
        reachable[(start+d+s)%p]=True
        for lag in range(1,max_lag+1):
            for x in range(k):
                if reachable[x]:
                    f[lag,start] |= np.uint64(1)<<np.uint64(x)
                    b[lag,x] |= np.uint64(1)<<np.uint64(start)
            next_pos=np.zeros(p,np.bool_)
            for x in range(p):
                if not reachable[x]:
                    continue
                partner=(x-d)%p
                if k>(x<k)+(partner<k and d!=0):
                    next_pos[(x+s)%p]=True
                if partner<k and partner!=x:
                    next_pos[(partner+s)%p]=True
            reachable=next_pos
    return f,b


@njit
def tighten(f,b,k,arcs,n):
    domains=np.full(n,(np.uint64(1)<<np.uint64(k))-np.uint64(1),np.uint64)
    changed=True
    while changed:
        changed=False
        for i,(a,c,d) in enumerate(arcs):
            old_a,old_c=domains[a],domains[c]
            if a==c:
                allowed=np.uint64(0)
                for v in range(k):
                    bit=np.uint64(1)<<np.uint64(v)
                    if f[d,v]&bit:
                        allowed|=bit
                domains[a]&=allowed
                if not domains[a]:
                    return i,domains
                changed |= old_a!=domains[a]
                continue
            out_a=out_c=np.uint64(0)
            for v in range(k):
                bit=np.uint64(1)<<np.uint64(v)
                if old_a&bit and f[d,v]&old_c:
                    out_a|=bit
                if old_c&bit and b[d,v]&old_a:
                    out_c|=bit
            if not out_a or not out_c:
                return i,domains
            domains[a],domains[c]=out_a,out_c
            changed |= old_a!=out_a or old_c!=out_c
    return -1,domains


def planted():
    for p in (3,5,7):
        for d,s in product(range(p),repeat=2):
            for k in range(1,p):
                f,b=relation(p,d,s,k,4)
                for i in range(k):
                    for lag in range(1,5):
                        valid=0
                        for word in product(range(k),repeat=lag-1):
                            deck=list(range(p))
                            for step,j in enumerate((i,*word)):
                                if step and deck[j]==i:
                                    break
                                partner=(j+d)%p
                                deck[j],deck[partner]=deck[partner],deck[j]
                                deck=deck[-s:]+deck[:-s] if s else deck
                            else:
                                position=deck.index(i)
                                if position<k:
                                    valid|=1<<position
                        assert int(f[lag,i])==valid
                        assert all(bool(valid>>j&1)==bool(int(b[lag,j])>>i&1) for j in range(k))
    rng=Random(50083)
    rows={}
    truth={}
    for n in ("A","B"):
        deck=rng.sample(range(83),83)
        word=rng.choices(range(38),k=118)
        values=[]
        for i in word:
            values.append(deck[i])
            j=(i+33)%83
            deck[i],deck[j]=deck[j],deck[i]
            deck=deck[-8:]+deck[:-8]
        rows[n]=values
        truth[n]=word
    nodes,arcs=edges(rows,0,None)
    f,b=relation(83,33,8,38,int(max(arcs[:,2])))
    failure,domains=tighten(f,b,38,arcs,len(set(nodes.values())))
    assert failure==-1 and all(int(domains[nodes[n,i]])>>h&1
                               for n,word in truth.items() for i,h in enumerate(word))


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    planted()
    cases=[(f"raw{start}_gap{gap or 0}",*edges(rows,start,gap))
           for start,gap in product((0,1),(None,11,12))]
    max_lag=max(int(max(arcs[:,2])) for _,_,arcs in cases)
    results={name:[] for name,_,_ in cases}
    for d,s in product(range(83),repeat=2):
        delta=(d+s)%83
        k=min(delta,83-delta)
        if not k:
            continue
        f,b=relation(83,d,s,k,max_lag)
        for name,nodes,arcs in cases:
            fail,domain=tighten(f,b,k,arcs,len(set(nodes.values())))
            outcome=dict(d=d,s=s,k=k,failed_at=int(fail))
            if fail<0:
                outcome.update(min_domain=min(int(x).bit_count() for x in domain),
                               median_domain=sorted(int(x).bit_count() for x in domain)[len(domain)//2])
            results[name].append(outcome)
    paths=(src,HERE/"PLAN.md",Path(__file__))
    data=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"result.json").write_text(json.dumps(data,separators=(",",":"))+"\n")
    for name,rows in results.items():
        counts=Counter(r["k"] for r in rows if r["failed_at"]<0)
        print(name,sum(counts.values()),sorted(counts.items()),flush=True)


if __name__=="__main__":
    main()
