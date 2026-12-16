"""Can one direction-ordered circle work with independent starting phases?"""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE, ROOT, P, make, advance, phase_masks, replay


@njit
def scan(rows,masks):
    best=-1
    winner=np.zeros(4,np.int64)
    survivors=[]
    histogram=np.zeros(rows.shape[1]+1,np.int64)
    for c in range(6):
        for a in range(24):
            for b in range(120):
                for z in range(120):
                    key=make(c,a,b,z,False)
                    depth=rows.shape[1]
                    for n in range(len(rows)):
                        got,_,_=advance(rows[n:n+1,:depth],key,33,8,41,masks)
                        depth=min(depth,got)
                        if not depth:
                            break
                    histogram[depth]+=1
                    if depth>best:
                        best=depth
                        winner[:]=np.array([c,a,b,z])
                    if depth==rows.shape[1]:
                        survivors.append((c,a,b,z))
    return best,winner,survivors,histogram


def keys_for(order,data):
    circle=make(*order,False).tolist()
    by_panel={}
    for n,a in data.items():
        lengths=[]
        for b in range(83):
            deck=circle[-b:]+circle[:-b] if b else circle
            lengths.append(len(replay(deck,a,33,8,41)))
        top=max(lengths)
        by_panel[n]=dict(length=top,phases=[b for b,v in enumerate(lengths) if v==top])
    return by_panel


def plant(data,order):
    rng=Random(50617)
    base=make(*order,False).tolist()
    output={}
    phases={}
    for n,seq in data.items():
        b=rng.randrange(83)
        a=base[-b:]+base[:-b] if b else base.copy()
        eyes=[]
        for _ in seq:
            h=rng.randrange(41)
            eyes.append(a[h])
            j=(h+33)%83
            a[h],a[j]=a[j],a[h]
            a=a[-8:]+a[:-8]
        output[n]=eyes
        phases[n]=b
    return output,phases


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    body={n:a[1:] for n,a in rows.items()}
    truth=(3,13,42,98)
    planted,phases=plant(body,truth)
    masks=phase_masks()
    output={}
    for name,data in (("actual",body),("plant",planted)):
        prefix=np.array([a[:16] for a in data.values()],np.int64)
        depth,key,keys,hist=scan(prefix,masks)
        assert sum(hist)==2073600
        pair=keys_for(tuple(key),data)
        assert depth==min(16,min(q["length"] for q in pair.values()))
        hits=0
        witnesses=[]
        for order in keys:
            results=keys_for(order,data)
            if all(r["length"]==len(data[n]) for n,r in results.items()):
                hits+=1
                if len(witnesses)<100:
                    witnesses.append(dict(order=order,panels=results))
        if name=="plant":
            assert truth in keys
            recovered=keys_for(truth,data)
            assert all(v in recovered[n]["phases"] for n,v in phases.items())
        output[name]=dict(depth=depth,order=key.tolist(),panels=pair,
                          histogram=hist.tolist(),fit_orders=len(keys),full_fit_orders=hits,
                          witnesses=witnesses)
        print(name,depth,len(keys),hits,flush=True)
    paths=(source,HERE/"PHASE_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"phase_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
