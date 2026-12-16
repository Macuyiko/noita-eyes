"""Unknown initial slot search with deterministic decoding of assigned cards."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
from numba import njit

from run import HERE, ROOT, PARAM, candidates, decode, reserve, simulate


@njit
def exchange(deck, inverse, a, b):
    x,y=deck[a],deck[b]
    deck[a],deck[b]=y,x
    inverse[x],inverse[y]=b,a


@njit
def dfs(seq,lengths,d,s,k,domain,order,deck,inverse,cursor,heads,
        original,used,counter,limit,best):
    counter[0]+=1
    score=sum(cursor)
    if score>best[0]:
        best[0]=score
    if counter[0]>limit:
        return -1
    panels,p=deck.shape
    pick=-1
    smallest=p+1
    chosen=np.empty(p,np.int64)
    for n in range(panels):
        t=cursor[n]
        if t==lengths[n]:
            continue
        x=seq[n,t]
        options=np.empty(p,np.int64)
        count=0
        for a in order:
            if used[a] or not domain[x,a]:
                continue
            good=True
            for m in range(panels):
                j=cursor[m]
                if j<lengths[m] and seq[m,j]==x and (inverse[m,a]+j*s)%p>=k:
                    good=False
                    break
            if good:
                options[count]=a
                count+=1
        if not count:
            return 0
        if count<smallest:
            smallest=count
            pick=x
            chosen[:count]=options[:count]
    if pick<0:
        return 1
    checkpoint=cursor.copy()
    for q in range(smallest):
        a=chosen[q]
        original[pick]=a
        used[a]=True
        valid=True
        for n in range(panels):
            while cursor[n]<lengths[n]:
                t=cursor[n]
                x=seq[n,t]
                z=original[x]
                if z<0:
                    break
                slot=inverse[n,z]
                if (slot+t*s)%p>=k:
                    valid=False
                    break
                heads[n,t]=slot
                exchange(deck[n],inverse[n],slot,(slot+d)%p)
                cursor[n]+=1
            if not valid:
                break
        outcome=0
        if valid:
            outcome=dfs(seq,lengths,d,s,k,domain,order,deck,inverse,cursor,heads,
                        original,used,counter,limit,best)
            if outcome!=0:
                return outcome
        for n in range(panels):
            while cursor[n]>checkpoint[n]:
                cursor[n]-=1
                slot=heads[n,cursor[n]]
                exchange(deck[n],inverse[n],slot,(slot+d)%p)
        original[pick]=-1
        used[a]=False
    return 0


def solve(rows,param,limit,seed):
    p,d,s,k=param
    domains=np.ones((p,p),np.bool_)
    for a in rows.values():
        for x,path in candidates(a,p,d,s,k).items():
            domains[x,:] &= np.array([i in path[0] for i in range(p)])
    lengths=np.array(list(map(len,rows.values())),np.int64)
    seq=np.full((len(rows),max(lengths)),-1,np.int64)
    for i,a in enumerate(rows.values()):
        seq[i,:len(a)]=a
    deck=np.tile(np.arange(p),(len(rows),1))
    inverse=deck.copy()
    cursor=np.zeros(len(rows),np.int64)
    heads=seq.copy()
    original=np.full(p,-1,np.int64)
    used=np.zeros(p,np.bool_)
    counter=np.zeros(1,np.int64)
    best=np.zeros(1,np.int64)
    order=np.array(Random(seed).sample(range(p),p))
    outcome=dfs(seq,lengths,d,s,k,domains,order,deck,inverse,cursor,heads,
                original,used,counter,limit,best)
    result=dict(status={-1:"UNKNOWN",0:"INFEASIBLE",1:"SAT"}[outcome],
                nodes=int(counter[0]),deepest_cells=int(best[0]))
    if outcome==1:
        key=[None]*p
        for x,a in enumerate(original):
            if a>=0:
                key[a]=x
        remaining=iter(x for x,a in enumerate(original) if a<0)
        key=[next(remaining) if x is None else x for x in key]
        words={n:decode(key,a,d,s,k) for n,a in rows.items()}
        assert all(simulate(key,words[n],d,s)==a for n,a in rows.items())
        result.update(deck=key,words=words)
    return result


def main():
    from itertools import permutations
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    for seq in ([3,4,0,1,2],[0]*5,[0,1,2,0,4,3,2]):
        expected=any(len(decode(list(a),seq,1,1,2))==len(seq)
                     for a in permutations(range(5)))
        assert (solve({"tiny":seq},(5,1,1,2),10000,501)["status"]=="SAT")==expected
    truth=json.loads((HERE/"plant.json").read_bytes())
    output={}
    for mode in ("plant","raw0","raw1"):
        if mode=="plant":
            full=truth["plant_full"]
            calibration=truth["calibration"]
        else:
            start=int(mode[-1])
            full={n:a[start:] for n,a in rows.items()}
            calibration={n:a[start:2*len(a)//3] for n,a in rows.items()}
        begin=perf_counter()
        result=solve(calibration,PARAM,2000000,5012026)
        reserve(result,full,calibration,PARAM)
        result["seconds"]=perf_counter()-begin
        output[mode]=result
        print(mode,{k:v for k,v in result.items() if k not in ("deck","words")},flush=True)
    paths=(source,HERE/"DECODER_PLAN.md",HERE/"run.py",HERE/"plant.json",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"decoder_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
