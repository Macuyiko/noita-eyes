"""Independent key replay and evaluation outside the twelve fitted W1 ties."""
import hashlib
import json
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
def audit(case,key):
    root=key["root"];heads=set(key["heads"]);d=case["delta"]
    assert sorted(root)==list(range(83))
    slots={c:i for i,c in enumerate(root)}
    results={}
    for name,row in rows.items():
        pos=0;word=[]
        for c in row[1:]:
            h=(slots[c]-pos)%83
            if h not in heads:break
            word.append(h);pos=(pos+1+d*(h==0))%83
        results[name]=word
    for name in ("E1","W1","E2"):
        assert len(results[name])==len(rows[name])-1
    assert not any((h-1-d*(h==0))%83 in heads for h in heads)
    u=results["W1"];v=results["E2"]
    assert [t for t,h in enumerate(u,1) if h==0]==[case["raw"]]
    return dict(raw=case["raw"],delta=d,heads=len(heads),
        e2_triggers=[i for i,h in enumerate(v,1) if h==0],
        w1_equal=[k for k in range(26) if u[33+k]==u[63+k]],
        cross_equal=[k for k in range(22) if u[29+k]==v[34+k]],
        e2_equal=[k for k in range(24) if v[38+k]==v[73+k]],
        other_body_prefix={p:len(w) for p,w in results.items() if p not in ("E1","E2","W1")})
if __name__=="__main__":
    path=here/"stutter_weak_packing.json"
    ds=[audit(r,k) for r in json.loads(path.read_bytes())["records"] for k in r["leaves"]]
    print(ds[0],flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=ds,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,path,Path(__file__))})))
