import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
r=json.loads((here/"result.json").read_bytes())
p=json.loads((here/"pairs.json").read_bytes())
for report in (r,p):
    for name,h in report["hashes"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
rows={n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
policies=json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]
groups=next(c["groups"] for c in policies if c["name"]=="P4")
assert sum(map(len,rows.values()))==1027
for name,c in p["results"].items():
    mate={}
    swaps=0
    for v,w in c["edges"]:
        assert v not in mate and w not in mate
        mate[v]=w
        mate[w]=v
        swaps+=v!=w
    assert 66 in mate
    assert (len(mate),swaps)==((16,1) if name=="one_pair" else (30,12))
    assert c["better"]=="unsat"
    for g in groups:
        for n,t in g:
            v=rows[n][t]
            if v not in mate or rows[n].index(v)!=t:
                continue
            for m,u in g:
                w=rows[m][u]
                read=mate[v] if (t-u)%2 else v
                assert read in rows[m][:u+1]
                if w in mate and rows[m].index(w)==u:
                    assert read==w
assert r["result"]["status"]=="unknown"
print("PASS hash, first-slot pair witnesses and search-scope audit")
