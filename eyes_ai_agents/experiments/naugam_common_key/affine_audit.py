"""Independent enumeration with literal rotated decks and explicit phases."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


@njit
def reaches(rows,d,s,a,b,k):
    for seq in rows:
        if (a*seq[0]+b)%83>=k:
            return False
    base=np.empty(83,np.int64)
    for x in range(83):
        base[(a*x+b)%83]=x
    for seq in rows:
        deck=base.copy()
        for eye in seq:
            h=-1
            for i in range(k):
                if deck[i]==eye:
                    h=i
                    break
            if h<0:
                return False
            j=(h+d)%83
            deck[h],deck[j]=deck[j],deck[h]
            if s:
                deck=np.concatenate((deck[-s:],deck[:-s]))
    return True


@njit
def count(rows):
    n=0
    for d in range(83):
        for s in range(83):
            delta=(d+s)%83
            k=min(delta,83-delta)
            if not k:
                continue
            for a in range(1,83):
                for b in range(83):
                    if reaches(rows,d,s,a,b,k):
                        n+=1
    return n


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=HERE/"affine_result.json"
    result=json.loads(prior.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    audit={}
    for start in (0,1):
        case=result["cases"][f"raw{start}_actual"]
        top=case["deepest"]
        params=case["best"]
        assert reaches(np.array([a[start:start+top] for a in rows.values()]),*params)
        failed=count(np.array([a[start:start+top+1] for a in rows.values()]))
        assert failed==0
        audit[start]=dict(best=top,next_depth_survivors=failed)
        print(start,audit[start],flush=True)
    paths=(source,prior,Path(__file__))
    payload=dict(results=audit,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"affine_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
