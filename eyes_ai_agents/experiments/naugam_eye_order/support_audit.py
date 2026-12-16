"""Independent full-corpus support minima, using the audited rank buckets."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numba import njit

from audit import HERE, ROOT, ordered


@njit
def minimum(rows,lengths,start):
    best=84
    for c in range(6):
        for a in range(24):
            for b in range(120):
                for d in range(120):
                    base=ordered(c,a,b,d,False)
                    initial=np.argsort(base)
                    seen=np.zeros(83,np.bool_)
                    count=0
                    for n in range(len(rows)):
                        positions=initial.copy()
                        deck=base.copy()
                        phase=0
                        for t in range(start,lengths[n]):
                            x=rows[n,t]
                            q=positions[x]
                            h=(q+phase)%83
                            if not seen[h]:
                                seen[h]=True
                                count+=1
                            if count>=best:
                                break
                            r=(q+33)%83
                            other=deck[r]
                            deck[q]=other
                            deck[r]=x
                            positions[other]=q
                            positions[x]=r
                            phase=(phase+8)%83
                        if count>=best:
                            break
                    best=min(best,count)
    return best


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    target=HERE/"support_result.json"
    result=json.loads(target.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
    lengths=np.array(list(map(len,rows.values())),np.int64)
    data=np.full((len(rows),max(lengths)),-1,np.int64)
    for i,row in enumerate(rows.values()):
        data[i,:len(row)]=row
    output={}
    for start in (0,1):
        count=minimum(data,lengths,start)
        assert count==result["results"][f"raw{start}_actual"]["count"]
        output[start]=int(count)
        print(start,count,flush=True)
    inputs=(source,target,HERE/"audit.py",Path(__file__))
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                        for p in inputs})
    (HERE/"support_audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
