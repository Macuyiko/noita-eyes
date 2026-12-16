"""Initial-slot matching relaxation with a shared reset."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE, ROOT, relation, tighten, edges


@njit
def first_read(p,d,s,k,tmax):
    f=np.zeros((tmax+1,p,2),np.uint64)
    for a in range(p):
        f[0,a,a//64]=np.uint64(1)<<np.uint64(a%64)
    for t in range(1,tmax+1):
        for a in range(p):
            b=(a-d)%p
            if k>(a<k)+(b<k and d!=0):
                f[t,(a+s)%p,:] |= f[t-1,a,:]
            if b<k and b!=a:
                f[t,(b+s)%p,:] |= f[t-1,a,:]
    return f


@njit
def domains_for_initial(f,heads,first,k):
    possible=np.full((83,2),np.uint64(0xffffffffffffffff),np.uint64)
    possible[:,1]=(np.uint64(1)<<np.uint64(19))-np.uint64(1)
    for x,t,node in first:
        low=high=np.uint64(0)
        for h in range(k):
            if heads[node]>>np.uint64(h)&np.uint64(1):
                low|=f[t,h,0]
                high|=f[t,h,1]
        possible[x,0]&=low
        possible[x,1]&=high
        if not (possible[x,0] or possible[x,1]):
            return x,possible
    return -1,possible


def matching(possible):
    options=[int(a)|(int(b)<<64) for a,b in possible]
    slots=[-1]*83

    def place(card,seen):
        pool=options[card]
        while pool:
            bit=pool&-pool
            pool^=bit
            if bit&seen[0]:
                continue
            seen[0]|=bit
            p=bit.bit_length()-1
            if slots[p]<0 or place(slots[p],seen):
                slots[p]=card
                return True
        return False

    for card in sorted(range(83),key=lambda c:options[c].bit_count()):
        if not place(card,[0]):
            return False
    return True


@njit
def prune_heads(f,heads,first,k,possible):
    changed=False
    for x,t,node in first:
        support=np.uint64(0)
        for h in range(k):
            if (f[t,h,0]&possible[x,0]) or (f[t,h,1]&possible[x,1]):
                support|=np.uint64(1)<<np.uint64(h)
        old=heads[node]
        heads[node]&=support
        if not heads[node]:
            return -1
        changed |= old!=heads[node]
    return int(changed)


@njit
def repeats(f,b,k,arcs,heads):
    changed=True
    while changed:
        changed=False
        for a,c,d in arcs:
            da,dc=heads[a],heads[c]
            if a==c:
                allowed=np.uint64(0)
                for v in range(k):
                    bit=np.uint64(1)<<np.uint64(v)
                    if f[d,v]&bit:
                        allowed|=bit
                heads[a]&=allowed
                if not heads[a]:
                    return False
                changed |= da!=heads[a]
                continue
            aa=cc=np.uint64(0)
            for v in range(k):
                bit=np.uint64(1)<<np.uint64(v)
                if da&bit and f[d,v]&dc:
                    aa|=bit
                if dc&bit and b[d,v]&da:
                    cc|=bit
            if not aa or not cc:
                return False
            heads[a],heads[c]=aa,cc
            changed |= da!=aa or dc!=cc
    return True


def case(rows,start,gap):
    nodes,arcs=edges(rows,start,gap)
    entries=[]
    for n,r in rows.items():
        seen=set()
        for t,x in enumerate(r[start:]):
            if x not in seen:
                entries.append((x,t,nodes[n,start+t]))
                seen.add(x)
    return nodes,arcs,np.array(entries,dtype=np.int64)


def screen(f,b,g,k,nodes,arcs,first):
    fail,heads=tighten(f,b,k,arcs,len(set(nodes.values())))
    assert fail==-1
    while True:
        fail,possible=domains_for_initial(g,heads,first,k)
        if fail!=-1:
            return "initial_slot_empty",heads,possible
        if not matching(possible):
            return "no_matching",heads,possible
        delta=prune_heads(g,heads,first,k,possible)
        if delta<0 or (delta>0 and not repeats(f,b,k,arcs,heads)):
            return "head_domain_empty",heads,possible
        if not delta:
            return "open",heads,possible


def controls():
    for p in (3,5):
        for d,s in product(range(p),repeat=2):
            for k in range(1,p):
                f=first_read(p,d,s,k,3)
                for a in range(p):
                    for t in range(4):
                        ends=set()
                        for word in product(range(k),repeat=t):
                            deck=list(range(p))
                            for h in word:
                                if deck[h]==a:
                                    break
                                partner=(h+d)%p
                                deck[h],deck[partner]=deck[partner],deck[h]
                                if s:
                                    deck=deck[-s:]+deck[:-s]
                            else:
                                ends.add(deck.index(a))
                        assert {h for h in range(p) if int(f[t,h,0])>>a&1}==ends
    rng=Random(50084)
    initial=rng.sample(range(83),83)
    rows,truth={},{}
    for n in ("A","B","C"):
        deck=initial.copy()
        word=rng.choices(range(41),k=118)
        output=[]
        for h in word:
            output.append(deck[h])
            j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-8:]+deck[:-8]
        rows[n],truth[n]=output,word
    nodes,arcs,first=case(rows,0,None)
    f,b=relation(83,33,8,41,int(max(arcs[:,2])))
    g=first_read(83,33,8,41,int(max(first[:,1])))
    state,heads,possible=screen(f,b,g,41,nodes,arcs,first)
    assert state=="open"
    assert all(int(heads[nodes[n,i]])>>h&1 for n,word in truth.items() for i,h in enumerate(word))
    assert all(int(possible[x,i//64])>>(i%64)&1 for i,x in enumerate(initial))


def main():
    src=ROOT/"data/corpus.json"
    prior=HERE/"result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    controls()
    allowed={name:{(r["d"],r["s"]):r["k"] for r in results if r["failed_at"]<0}
             for name,results in json.loads(prior.read_bytes())["results"].items()}
    cases={f"raw{start}_gap{gap or 0}":case(rows,start,gap)
           for start,gap in product((0,1),(None,11,12))}
    max_lag=max(int(max(arcs[:,2])) for _,arcs,_ in cases.values())
    max_first=max(int(max(first[:,1])) for _,_,first in cases.values())
    output={name:[] for name in cases}
    for d,s in sorted(set().union(*(set(a) for a in allowed.values()))):
        k=min((d+s)%83,83-(d+s)%83)
        f,b=relation(83,d,s,k,max_lag)
        g=first_read(83,d,s,k,max_first)
        for name,inputs in cases.items():
            if (d,s) in allowed[name]:
                state,_,_=screen(f,b,g,k,*inputs)
                output[name].append(dict(d=d,s=s,k=k,status=state))
    for name,reports in output.items():
        counts=Counter(r["status"] for r in reports)
        options=[(r["d"],r["s"],r["k"]) for r in reports if r["status"]=="open"]
        print(name,counts,"open first ten",options[:10],flush=True)
    paths=(src,prior,HERE/"RESET_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"reset_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
