"""Direct completion of separable lag-table keys through modular pivots."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from run import HERE,ROOT,P,equations,groups
from separable import echelon,decode


@njit
def find(pivot,free,weights,seed,limit):
    np.random.seed(seed)
    order=np.arange(P)
    key=np.full(P,-1,np.int64)
    chosen=np.zeros(P,np.bool_)
    for attempt in range(1,limit+1):
        for i in range(len(free)):
            j=np.random.randint(i,P)
            order[i],order[j]=order[j],order[i]
        chosen[:]=False
        for i in range(len(free)):
            chosen[order[i]]=True
            key[free[i]]=order[i]
        valid=True
        for r in range(len(pivot)):
            value=0
            for i in range(len(free)):
                value+=weights[r,i]*order[i]
            value=(-value)%P
            if chosen[value]:
                valid=False
                break
            chosen[value]=True
            key[pivot[r]]=value
        if valid:
            cursor=0
            for x in range(P):
                if key[x]<0:
                    while chosen[cursor]:
                        cursor+=1
                    key[x]=cursor
                    chosen[cursor]=True
            return key,attempt
    return np.empty(0,np.int64),limit


def construct(rows,ties,seed):
    basis=echelon(equations(rows,ties))
    projected={j-2*P:r[2*P:].copy() for j,r in basis.items() if j>=2*P}
    pivots=sorted(projected)
    for i in reversed(pivots):
        for j in pivots:
            if j>=i:
                break
            projected[j]=(projected[j]-projected[j][i]*projected[i])%P
    free=sorted({i for r in projected.values() for i,x in enumerate(r) if x and i not in projected})
    values,attempt=find(np.array(pivots,np.int64),np.array(free,np.int64),
                        np.array([projected[j][free] for j in pivots],np.int64).reshape((len(pivots),len(free))),
                        seed,5000000)
    result=dict(rank=len(basis),projected=len(pivots),free=len(free),attempts=attempt)
    if not len(values):
        return result
    joint=np.concatenate((np.zeros(2*P,np.int64),values))
    for i,row in sorted(basis.items(),reverse=True):
        if i<2*P:
            joint[i]=-int(row[i+1:]@joint[i+1:])%P
    assert all(row@joint%P==0 for row in basis.values())
    f,g,q=joint.reshape((3,P)).tolist()
    out=decode(rows,f,g,q)
    assert all(len({out[n][i-2] for n,i in tie})==1 for tie in ties)
    result.update(f=f,g=g,q=q,inputs=len({x for v in out.values() for x in v}))
    return result


def main():
    source=ROOT/"data/corpus.json"
    coords=ROOT/"experiments/marker_policy_dependence/result.json"
    prior=HERE/"result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    windows=json.loads(coords.read_bytes())["maximal"]
    plants=json.loads(prior.read_bytes())["results"]
    reports={}
    for gap in (11,12):
        ties=groups(windows,gap,True)
        for name,data,cal in (("full",rows,ties),("prefix",rows,ties[:-8]),
                              ("plant",plants[f"joint{gap}_plant"]["data"],ties)):
            result=construct(data,cal,50883+gap)
            if name=="prefix" and "q" in result:
                decoded=decode(data,result["f"],result["g"],result["q"])
                result["reserved"]=[[decoded[n][i-2] for n,i in tie] for tie in ties[-8:]]
            reports[f"{gap}_{name}"]=result
            print(gap,name,result["projected"],result["free"],result["attempts"],
                  result.get("inputs"),sum(len(set(r))==1 for r in result.get("reserved",[])),flush=True)
    paths=(source,coords,prior,HERE/"CONSTRUCT_PLAN.md",HERE/"run.py",HERE/"separable.py",Path(__file__))
    payload=dict(results=reports,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in paths})
    (HERE/"construct_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
