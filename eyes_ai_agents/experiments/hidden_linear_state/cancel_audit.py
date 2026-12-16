"""Verify coefficient-independent contradictions directly on raw windows."""
from hashlib import sha256
import json
from pathlib import Path

from audit import HERE,ROOT,source,equations

corpus=ROOT/"data/corpus.json"
coords=ROOT/"experiments/marker_policy_dependence/result.json"
rows=json.loads(corpus.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
windows=json.loads(coords.read_bytes())["maximal"]
path=HERE/"cancel_result.json"
data=json.loads(path.read_bytes())
assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in data["hashes"].items())
checks={}
for name,r in data["results"].items():
    proof=r["strongest"]
    if proof is None:
        continue
    gap=12 if "12" in name else 11 if ("11" in name or name=="shared_joint") else None
    reg=not name.startswith("gap")
    order=proof["d"]
    vectors,sites=equations(rows,source.policies(windows,gap,reg),order)
    if name=="shared_joint":
        other,_=equations(rows,source.policies(windows,12,True),order)
        vectors &= other
    sums=[[0]*83 for _ in range(order+1)]
    for term in proof["terms"]:
        a,i,b,j=term["end"]
        assert (a,i,b,j) in sites
        direct=tuple(x for k in range(order,-1,-1) for x in (rows[a][i-k],rows[b][j-k]))
        assert list(direct)==term["sequence"]
        backwards=tuple(x for k in range(0,len(direct),2) for x in direct[len(direct)-2-k:len(direct)-k])
        assert backwards in vectors
        for t in range(order+1):
            x,y=direct[2*t:2*t+2]
            sums[t][x]+=term["weight"]
            sums[t][y]-=term["weight"]
    result=[[x%83 for x in s] for s in sums]
    assert all(not any(s) for s in result[:-1])
    assert result[-1]==proof["target"]
    assert len([x for x in result[-1] if x])==2
    checks[name]=proof["pair"]
files=(corpus,coords,path,HERE/"audit.py",Path(__file__))
payload=dict(checks=checks,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                   for p in files})
(HERE/"cancel_audit.json").write_text(json.dumps(payload,indent=2)+"\n")
print(checks)
