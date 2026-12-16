"""Independently audit the minimum when a swap actually moves cards."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from support_audit import HERE, ROOT


@njit
def check(rows,lengths,start,example):
    p=83
    best=84
    seen=np.empty(p,np.bool_)
    pos=np.empty(p,np.int64)
    deck=pos.copy()
    ds=[33] if example else list(range(1,p))
    ss=[8] if example else list(range(p))
    for d in ds:
        for s in ss:
            for a in range(1,p):
                seen[:]=False
                size=0
                for n in range(len(rows)):
                    for x in range(p):
                        q=(a*x)%p
                        pos[x]=q
                        deck[q]=x
                    time=0
                    for t in range(start,lengths[n]):
                        x=rows[n,t]
                        q=pos[x]
                        h=(q+time*s)%p
                        if not seen[h]:
                            seen[h]=True
                            size+=1
                        if size>=best:
                            break
                        r=(q+d)%p
                        y=deck[r]
                        deck[q],deck[r]=y,x
                        pos[x],pos[y]=r,q
                        time+=1
                    if size>=best:
                        break
                if size<best:
                    best=size
    return best


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    lengths=np.array(list(map(len,rows.values())),np.int64)
    arrays=np.full((len(rows),max(lengths)),-1,np.int64)
    for i,row in enumerate(rows.values()):
        arrays[i,:len(row)]=row
    results={}
    for start in (0,1):
        results[start]=dict(nonzero=check(arrays,lengths,start,False),
                            example=check(arrays,lengths,start,True))
        print(start,results[start],flush=True)
    paths=(source,HERE/"NONZERO_PLAN.md",Path(__file__))
    out=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"nonzero_result.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
