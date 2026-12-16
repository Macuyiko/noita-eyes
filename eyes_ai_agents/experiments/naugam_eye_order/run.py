"""Enumerate visible quinary direction rankings as compact initial keys."""
from hashlib import sha256
from itertools import permutations,product
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
COORD=np.array(list(permutations(range(3))),np.int64)
RANK5=np.array(list(permutations(range(5))),np.int64)
RANK4=np.array(list(permutations(range(4))),np.int64)
PLANT_SHARED=(33,8,4,67,67,67,29,41)
PLANT_INDEPENDENT=(33,8,3,13,42,98,17,41)


@njit
def make(coord,x,y,z,shared):
    r0=RANK5[x] if shared else RANK4[x]
    r1=RANK5[y]
    r2=RANK5[z]
    ranks=(r0,r1,r2)
    result=np.empty(P,np.int64)
    n=0
    multiplier=(25,5,1)
    order=COORD[coord]
    for a in ranks[order[0]]:
        for b in ranks[order[1]]:
            for c in ranks[order[2]]:
                v=a*multiplier[order[0]]+b*multiplier[order[1]]+c*multiplier[order[2]]
                if v<P:
                    result[n]=v
                    n+=1
    assert n==P
    return result


@njit
def phase_masks():
    masks=np.zeros((42,P,2),np.uint64)
    for k in range(1,42):
        for h in range(P):
            for phase in range(P):
                if (h+phase)%P<k:
                    masks[k,h,phase//64] |= np.uint64(1)<<np.uint64(phase%64)
    return masks


@njit
def advance(rows,key,d,s,k,masks):
    n=len(rows)
    decks=np.empty((n,P),np.int64)
    slots=decks.copy()
    for i in range(n):
        for q,x in enumerate(key):
            decks[i,q]=x
            slots[i,x]=q
    low=np.uint64(0xffffffffffffffff)
    high=(np.uint64(1)<<np.uint64(19))-np.uint64(1)
    for t in range(rows.shape[1]):
        prior_l,prior_h=low,high
        for i in range(n):
            x=rows[i,t]
            pos=slots[i,x]
            head=(pos+t*s)%P
            low &= masks[k,head,0]
            high &= masks[k,head,1]
            if not (low or high):
                return t,prior_l,prior_h
            j=(pos+d)%P
            y=decks[i,j]
            decks[i,pos],decks[i,j]=y,x
            slots[i,x],slots[i,y]=j,pos
    return rows.shape[1],low,high


@njit
def scan(rows,shared,masks):
    best=-1
    depth_count=np.zeros(rows.shape[1]+1,np.int64)
    winners=[]
    pmax=120 if shared else 24
    for c in range(6):
        for p in range(pmax):
            for q in range(1 if shared else 120):
                for r in range(1 if shared else 120):
                    y,z=(p,p) if shared else (q,r)
                    key=make(c,p,y,z,shared)
                    for d in range(83 if shared else 33,0,-1):
                        if shared:
                            d-=1
                        for s in range(83 if shared else 9):
                            if not shared and s!=8:
                                continue
                            delta=(d+s)%83
                            k=min(delta,83-delta)
                            if not k:
                                continue
                            depth,low,high=advance(rows,key,d,s,k,masks)
                            depth_count[depth]+=1
                            if depth>=best:
                                if depth>best:
                                    best=depth
                                    winners.clear()
                                for b in range(P):
                                    bit=np.uint64(1)<<np.uint64(b%64)
                                    if bit & (low if b<64 else high):
                                        winners.append((d,s,c,p,y,z,b,k))
                        if not shared:
                            break
    return depth_count,winners


def deck(param,shared):
    d,s,c,p,q,r,b,k=param
    key=make(c,p,q,r,shared).tolist()
    if b:
        key=key[-b:]+key[:-b]
    return key


def replay(key,eyes,d,s,k):
    a=key.copy()
    heads=[]
    for x in eyes:
        h=a.index(x)
        if h>=k:
            break
        heads.append(h)
        j=(h+d)%P
        a[h],a[j]=a[j],a[h]
        if s:
            a=a[-s:]+a[:-s]
    return heads


def plant(rows,param,shared,seed):
    d,s,c,p,q,r,b,k=param
    rng=Random(seed)
    paths={():deck(param,shared)}
    heads={}
    output={}
    for name,a in rows.items():
        parent=()
        seq=[]
        for x in a:
            child=parent+(x,)
            if child not in paths:
                allowed=set(range(k))-{h for path,h in heads.items() if path[:-1]==parent}
                h=rng.choice(sorted(allowed))
                heads[child]=h
                state=paths[parent].copy()
                j=(h+d)%P
                state[h],state[j]=state[j],state[h]
                paths[child]=state[-s:]+state[:-s] if s else state
            seq.append(paths[parent][heads[child]])
            parent=child
        output[name]=seq
    return output


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    masks=phase_masks()
    cases={}
    for start in (0,1):
        actual={n:r[start:] for n,r in rows.items()}
        for shared in (True,False):
            truth=PLANT_SHARED if shared else PLANT_INDEPENDENT
            planted=plant(actual,truth,shared,50683+start)
            for name,data in (("plant",planted),("actual",actual)):
                prefix=np.array([r[:16] for r in data.values()],np.int64)
                counts,params=scan(prefix,shared,masks)
                depth=max(i for i,x in enumerate(counts) if x)
                assert sum(counts)==(6*120*6806 if shared else 6*24*120*120)
                if name=="plant":
                    assert truth in params
                # Freeze all candidates at depth16. At a shorter
                # maximum retain the count and one reproducible key.
                output=[]
                for p in params if depth==16 else params[:1]:
                    key=deck(p,shared)
                    d,s,*_,k=p
                    lengths={n:len(replay(key,r,d,s,k)) for n,r in data.items()}
                    assert min(16,min(lengths.values()))==depth
                    output.append(dict(params=p,key=key,lengths=lengths))
                case=dict(depth=depth,counts=counts.tolist(),tied=len(params),witnesses=output)
                if name=="plant":
                    case.update(data=planted,truth=truth)
                label=f"raw{start}_{'shared' if shared else 'independent'}_{name}"
                cases[label]=case
                print(label,depth,len(params),flush=True)
    paths=(source,HERE/"PLAN.md",Path(__file__))
    payload=dict(results=cases,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
