import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for p,h in report["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]


def signature(seq):
    return tuple(seq.index(v) for v in seq)


checked = 0
for g in report["groups"]:
    for p in g["pairs"]:
        (a,i),(b,j) = p["anchor"]
        x,y = rows[a],rows[b]
        lo = max(1-i,1-j)
        hi = min(len(x)-i,len(y)-j)
        a0,b0 = x[i],y[j]
        valid = []
        for s in range(lo,1):
            for e in range(1,hi+1):
                A = x[i+s:i]+x[i+1:i+e]
                B = y[j+s:j]+y[j+1:j+e]
                if signature(A)!=signature(B):
                    continue
                assert a0 not in A and b0 not in B
                assert signature(x[i+s:i+e])==signature(y[j+s:j+e])
                valid.append((s,e,"free",len(A)-len(set(A))))
        endpoints = {(s,e) for s,e,_,_ in valid}
        assert [list(r) for r in valid if (r[0]-1,r[1]) not in endpoints
                and (r[0],r[1]+1) not in endpoints]==p["maximal"]
        assert p["best"]=={"free":list(max(((s,e,k) for s,e,_,k in valid),key=lambda r:(r[1]-r[0],r[2],-r[0])))}
        checked += len(valid)
print("PASS independent masked and unmasked signatures",checked,"compatible intervals")
