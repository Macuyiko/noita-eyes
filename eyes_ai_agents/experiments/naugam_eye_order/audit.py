"""Check the prefix exclusions with an independent rank and circle calculation."""
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORDERS=np.array(list(permutations(range(3))),np.int64)
R5=np.argsort(np.array(list(permutations(range(5))),np.int64),axis=1)
R4=np.argsort(np.array(list(permutations(range(4))),np.int64),axis=1)


@njit
def ordered(c,i,j,k,shared):
    positions=np.full(125,-1,np.int64)
    first=R5[i] if shared else R4[i]
    ranks=(first,R5[j],R5[k])
    for x in range(83):
        digits=(x//25,x//5%5,x%5)
        q=0
        for ax in ORDERS[c]:
            q=5*q+ranks[ax][digits[ax]]
        assert positions[q]==-1
        positions[q]=x
    return positions[positions>=0]


@njit
def fit(rows,key,d,s,k):
    occupied=np.zeros(83,np.bool_)
    used=0
    lookup=np.argsort(key)
    for seq in rows:
        order=key.copy()
        positions=lookup.copy()
        frame=0
        for eye in seq:
            q=positions[eye]
            h=(q+frame)%83
            if not occupied[h]:
                occupied[h]=True
                used+=1
                if used>k:
                    return False
            p=(q+d)%83
            y=order[p]
            positions[y],positions[eye]=q,p
            order[p],order[q]=eye,y
            frame=(frame+s)%83
    # Compare the circular gaps between consecutive used
    # positions. A gap of g steps allows width 84-g.
    first=last=-1
    longest=0
    for i in range(83):
        if occupied[i]:
            if first<0:
                first=i
            else:
                longest=max(longest,i-last)
            last=i
    longest=max(longest,83+first-last)
    return 84-longest<=k


@njit
def check(rows,shared):
    count=0
    for c in range(6):
        for i in range(120 if shared else 24):
            for j in range(1 if shared else 120):
                for k in range(1 if shared else 120):
                    key=ordered(c,i,i if shared else j,i if shared else k,shared)
                    if shared:
                        for d in range(83):
                            for s in range(83):
                                p=(d+s)%83
                                width=min(p,83-p)
                                if width and fit(rows,key,d,s,width):
                                    count+=1
                    elif fit(rows,key,33,8,41):
                        count+=1
    return count


def replay(rows,param,key):
    d,s,c,i,j,l,b,k=param
    key=key.copy()
    if b:
        key=key[-b:]+key[:-b]
    counts={}
    for n,seq in rows.items():
        a=key.copy()
        prefix=0
        for x in seq:
            h=a.index(x)
            if h>=k:
                break
            p=(h+d)%83
            a[p],a[h]=a[h],a[p]
            if s:
                a=a[-s:]+a[:-s]
            prefix+=1
        counts[n]=prefix
    return key,counts


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    path=HERE/"result.json"
    result=json.loads(path.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    proof={}
    for name,case in result["results"].items():
        s=int(name[3])
        shared="_shared_" in name
        data=case.get("data") or {n:r[s:] for n,r in rows.items()}
        for w in case["witnesses"]:
            _,_,c,i,j,l,_,_=w["params"]
            plain=ordered(c,i,j,l,shared).tolist()
            key,lengths=replay(data,w["params"],plain)
            assert key==w["key"] and lengths==w["lengths"]
        if name.endswith("actual"):
            assert case["depth"]<16
            cap=case["depth"]+1
            impossible=check(np.array([r[:cap] for r in data.values()]),shared)
            assert impossible==0
            proof[name]=dict(depth=cap-1,next_depth_survivors=impossible)
            print(name,proof[name],flush=True)
    files=(source,path,Path(__file__))
    payload=dict(proof=proof,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in files})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
