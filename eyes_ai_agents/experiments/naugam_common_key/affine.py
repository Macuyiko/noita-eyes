"""Finite scan of affine initial orders with all no-double offset pairs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE, ROOT, P, trie


@njit
def scan(prefix,width):
    reach=np.zeros(width+1,np.int64)
    depth_best=-1
    survivors=[]
    for d in range(P):
        for s in range(P):
            delta=(d+s)%P
            k=min(delta,P-delta)
            if not k:
                continue
            for a in range(1,P):
                slot=np.empty((len(prefix),P),np.int64)
                deck=slot.copy()
                for n in range(len(prefix)):
                    for x in range(P):
                        pos=(a*x)%P
                        slot[n,x]=pos
                        deck[n,pos]=x
                phases=np.ones(P,np.bool_)
                old=phases.copy()
                last=0
                for t in range(width):
                    old[:]=phases
                    for n in range(len(prefix)):
                        x=prefix[n,t]
                        pos=slot[n,x]
                        h=(pos+t*s)%P
                        for phase in range(P):
                            phases[phase] &= (h+phase)%P<k
                        partner=(pos+d)%P
                        y=deck[n,partner]
                        deck[n,pos],deck[n,partner]=y,x
                        slot[n,x],slot[n,y]=partner,pos
                        if not np.any(phases):
                            break
                    if not np.any(phases):
                        break
                    last=t+1
                reach[last]+=1
                if last==width:
                    for b in range(P):
                        if phases[b]:
                            survivors.append((d,s,a,b,k))
                if last>depth_best:
                    depth_best=last
                    opts=phases if last==width else old
                    b=next_phase(opts)
                    best=(d,s,a,b,k)
    return reach,survivors,best


@njit
def next_phase(phases):
    for b in range(len(phases)):
        if phases[b]:
            return b
    return -1


def literal(rows,param):
    d,s,a,b,k=param
    base=[None]*P
    for x in range(P):
        base[(a*x+b)%P]=x
    output={}
    for n,r in rows.items():
        deck=base.copy()
        word=[]
        for x in r:
            h=deck.index(x)
            if h>=k:
                break
            word.append(h)
            j=(h+d)%P
            deck[h],deck[j]=deck[j],deck[h]
            if s:
                deck=deck[-s:]+deck[:-s]
        output[n]=word
    return output


def plant(rows,seed,param):
    d,s,a,b,k=param
    rng=Random(seed)
    base=[None]*P
    for x in range(P):
        base[(a*x+b)%P]=x
    children,ends,_=trie(rows)
    paths={}
    def walk(v,deck,seq):
        paths[v]=seq
        for w,h in zip(children[v].values(),rng.sample(range(k),len(children[v])),strict=True):
            copy=deck.copy()
            j=(h+d)%P
            copy[h],copy[j]=copy[j],copy[h]
            walk(w,copy[-s:]+copy[:-s] if s else copy,seq+[deck[h]])
    walk(0,base,[])
    return dict(zip(rows,(paths[v] for v in ends),strict=True))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    cases={}
    truth=(33,8,11,17,41)
    for framing in (0,1):
        actual={n:r[framing:] for n,r in rows.items()}
        synthetic=plant(actual,50390+framing,truth)
        for name,data in (("plant",synthetic),("actual",actual)):
            depth,keys,best=scan(np.array([r[:16] for r in data.values()]),16)
            assert sum(depth)==83*82*82
            if name=="plant":
                assert truth in keys
            witnesses=[]
            for key in keys:
                words=literal(data,key)
                assert min(map(len,words.values()))>=16
                witnesses.append(dict(params=key,lengths={n:len(w) for n,w in words.items()}))
            best_lengths={n:len(w) for n,w in literal(data,best).items()}
            top=max(i for i,x in enumerate(depth) if x)
            assert min(16,min(best_lengths.values()))==top
            report=dict(depth_counts=depth.tolist(),deepest=top,best=best,
                        best_lengths=best_lengths,survivors=witnesses)
            cases[f"raw{framing}_{name}"]=report
            print(framing,name,top,len(keys),best_lengths,flush=True)
    paths=(source,HERE/"AFFINE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(cases=cases,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"affine_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
