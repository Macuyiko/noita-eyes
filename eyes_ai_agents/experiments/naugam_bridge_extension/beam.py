"""Search two-card neighborhoods around near-feasible full-panel decks."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from repair import HERE, ROOT, P, inspect, plant, replay, decode


@njit
def neighbors(key,eye):
    word=np.empty(len(eye),np.int64)
    bad=np.empty(2*len(eye),np.int64)
    desired=bad.copy()
    state=np.empty(P,np.int64)
    origins=state.copy()
    costs=np.empty(P*(P-1)//2,np.float64)
    stats=np.empty((len(costs),4),np.int64)
    i=0
    for a in range(P):
        for b in range(a+1,P):
            key[a],key[b]=key[b],key[a]
            cost,_,illegal,unequal=inspect(key,eye,word,bad,desired,state,origins)
            costs[i]=cost
            stats[i,0],stats[i,1],stats[i,2],stats[i,3]=a,b,illegal,unequal
            key[a],key[b]=key[b],key[a]
            i+=1
    order=np.argsort(costs)[:48]
    return costs[order],stats[order]


def beam(eyes,starts):
    selected=[(r["score"],tuple(r["center"]),r["illegal"],r["unequal"])
              for r in starts if r["score"]>0]
    history=set()
    best=min(selected)
    arrays=np.array(eyes)
    for round_number in range(32):
        new={}
        for _,deck,_,_ in selected:
            history.add(deck)
            scores,meta=neighbors(np.array(deck),arrays)
            for score,(a,b,illegal,unequal) in zip(scores,meta,strict=True):
                key=list(deck)
                key[a],key[b]=key[b],key[a]
                key=tuple(key)
                if key not in history:
                    new[key]=(float(score),key,int(illegal),int(unequal))
        selected=sorted(new.values())[:48]
        if selected:
            best=min(best,selected[0])
        if not selected or best[0]==0:
            break
    cost,key,illegal,unequal=best
    return dict(score=cost,center=key,illegal=illegal,unequal=unequal,
                rounds=round_number+1,expanded=len(history))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=HERE/"repair_result.json"
    input=json.loads(prior.read_bytes())["results"]
    output={}
    for n,eye in (("plant",plant()[0]),("W1",rows["W1"])):
        r=beam(eye,input[n])
        if r["score"]==0:
            initial,word=replay(eye,list(r["center"]))
            r.update(initial=initial,word=word)
            if n=="W1":
                r["frozen_common_reset"]={p:len(decode(initial,a,33,8,41)) for p,a in rows.items()}
        output[n]=r
        print(n,{k:v for k,v in r.items() if k not in ("center","initial","word")},flush=True)
    paths=(source,prior,HERE/"BEAM_PLAN.md",HERE/"repair.py",HERE/"run.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"beam_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
