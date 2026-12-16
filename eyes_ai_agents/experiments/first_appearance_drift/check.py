import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here / "result.json").read_bytes())
for name,h in report["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
for a,b,t in (("E1","W1",34),("E1","W1",35),("E1","W1",36)):
    for n in (a,b):
        row = rows[n]
        assert 27 not in row[1:t] and row[t] not in row[1:t]
    assert rows[a][t]!=rows[b][t]
    for p in policies["policies"]:
        if p["name"] in ("full139","P4","P4_data"):
            assert any([a,t-1] in g and [b,t-1] in g for g in p["groups"])
for p in ("full139","P4","P4_data"):
    assert all(c[0]=="COLLISION" for c in report["cases"][p+"_True"]["checks"])
    case = report["cases"][p+"_False"]
    assert [s for s,c in zip(report["representatives"],case["checks"],strict=True) if c[0]!="OPEN"] == [[0,0],[0,1]]
    # Verify the open cases independently by propagating from every vertex.
    rules = [(tuple(x[1]),tuple(y[1]),x[2][0]-y[2][0],x[2][1]-y[2][1]) for x,y in case["edges"]]
    nodes = {v for x,y,_,_ in rules for v in (x,y)}
    for stride in range(83):
        for start in nodes:
            values = {start:0}
            for _ in nodes:
                for x,y,a,b in rules:
                    d = (a+stride*b)%83
                    if x in values:
                        assert values.setdefault(y,(values[x]+d)%83)==(values[x]+d)%83
                    if y in values:
                        assert values.setdefault(x,(values[y]-d)%83)==(values[y]-d)%83
            assert len(set(values.values()))==len(values)
print("PASS independent raw witnesses and all 83 nonzero phase-zero stride ratios")
