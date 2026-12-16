"""Independent support minimum via separate panel walks and cutoff."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


@njit
def minimum(rows,lengths,start):
    p=83
    best=84
    seen=np.empty(p,np.bool_)
    pos=np.empty(p,np.int64)
    cards=pos.copy()
    for a in range(1,p):
        for d in range(p):
            for s in range(p):
                seen[:]=False
                count=0
                for n in range(len(rows)):
                    for x in range(p):
                        q=(a*x)%p
                        pos[x]=q
                        cards[q]=x
                    origin=0
                    for t in range(start,lengths[n]):
                        eye=rows[n,t]
                        u=pos[eye]
                        h=(u+origin)%p
                        if not seen[h]:
                            seen[h]=True
                            count+=1
                            if count>=best:
                                break
                        v=(u+d)%p
                        other=cards[v]
                        cards[u],cards[v]=other,eye
                        pos[eye],pos[other]=v,u
                        origin=(origin+s)%p
                    if count>=best:
                        break
                if count<best:
                    best=count
    return best


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    path=HERE/"support_result.json"
    results=json.loads(path.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in results["hashes"].items())
    lengths=np.array(list(map(len,rows.values())),np.int64)
    arrays=np.full((len(rows),max(lengths)),-1,np.int64)
    for i,row in enumerate(rows.values()):
        arrays[i,:len(row)]=row
    audited={}
    for start in (0,1):
        actual=minimum(arrays,lengths,start)
        assert actual==results["results"][f"raw{start}_actual"]["min_support"]
        audited[start]=int(actual)
        print(start,actual,flush=True)
    files=(source,path,Path(__file__))
    payload=dict(min_support=audited,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                           for p in files})
    (HERE/"support_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
