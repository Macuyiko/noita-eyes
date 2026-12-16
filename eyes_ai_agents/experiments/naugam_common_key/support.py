"""Exact support and circular width over compact affine initial keys."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from affine import plant
from run import HERE, ROOT, trie


@njit
def scan(events):
    p=83
    deck=np.empty(p,np.int64)
    positions=deck.copy()
    used=np.empty(p,np.bool_)
    head=np.empty(len(events)//2+1,np.int64)
    support_counts=np.zeros(p+1,np.int64)
    width_counts=support_counts.copy()
    best_support=best_width=p+1
    winners=np.empty((2,4),np.int64)
    for d in range(p):
        for s in range(p):
            for a in range(1,p):
                for x in range(p):
                    q=(a*x)%p
                    positions[x]=q
                    deck[q]=x
                used[:]=False
                for node,x,t in events:
                    if node>0:
                        q=positions[x]
                        head[node]=q
                        used[(q+t*s)%p]=True
                    else:
                        q=head[-node]
                    r=(q+d)%p
                    x,y=deck[q],deck[r]
                    deck[q],deck[r]=y,x
                    positions[x],positions[y]=r,q
                size=np.sum(used)
                support_counts[size]+=1
                if size<best_support:
                    best_support=size
                    winners[0,:]=np.array([d,s,a,0])
                longest=0
                length=0
                b=0
                for q in range(2*p):
                    if used[q%p]:
                        if length>longest:
                            longest=length
                            b=(-q)%p
                        length=0
                    else:
                        length+=1
                width=p-longest
                width_counts[width]+=1
                if width<best_width:
                    best_width=width
                    winners[1,:]=np.array([d,s,a,b])
    return support_counts,width_counts,winners


def literal(rows,param):
    d,s,a,b=map(int,param)
    base=[None]*83
    for x in range(83):
        base[(a*x+b)%83]=x
    used=set()
    for seq in rows.values():
        deck=base.copy()
        for x in seq:
            h=deck.index(x)
            used.add(h)
            j=(h+d)%83
            deck[h],deck[j]=deck[j],deck[h]
            if s:
                deck=deck[-s:]+deck[:-s]
    return sorted(used)


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    results={}
    for start in (0,1):
        actual={n:r[start:] for n,r in rows.items()}
        synthetic=plant(actual,50390+start,(33,8,11,17,41))
        for name,data in (("plant",synthetic),("actual",actual)):
            support,width,keys=scan(trie(data)[2])
            assert sum(support)==sum(width)==83**2*82
            size=next(i for i,x in enumerate(support) if x)
            span=next(i for i,x in enumerate(width) if x)
            a,b=[literal(data,key) for key in keys]
            assert len(a)==size and max(b)+1==span
            if name=="plant":
                assert span<=41
            report=dict(support_counts=support.tolist(),width_counts=width.tolist(),
                        min_support=size,min_width=span,keys=keys.tolist(),
                        supports=[a,b])
            results[f"raw{start}_{name}"]=report
            print(start,name,size,span,keys.tolist(),flush=True)
    paths=(source,HERE/"SUPPORT_PLAN.md",HERE/"affine.py",HERE/"run.py",Path(__file__))
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"support_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
