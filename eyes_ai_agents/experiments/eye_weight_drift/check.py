import hashlib
import json
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for name,digest in report["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = {p["name"]:p["groups"] for p in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}
assert rows["E3"][30:32]==[81,22] and rows["W3"][29:31]==[81,42]
for name,result in report["cases"].items():
    policy,shared,first = name.split("_",1)[0], *name.rsplit("_",2)[1:]
    if name.startswith("P4_data"):
        policy = "P4_data"
    if shared=="False":
        assert result["witness"] is None
        continue
    witness = result["witness"]
    assert witness["cards"]==[22,42] and len(witness["proof"])==2
    total = Counter()
    for index,weight in witness["proof"].items():
        a,b = result["cells"][int(index)]
        assert any([a[0],a[1]-1] in g and [b[0],b[1]-1] in g for g in policies[policy])
        for (n,t),sign in [(a,1),(b,-1)]:
            row = rows[n]
            assert row[t] not in row[1:t] and 27 not in row[1:t]
            total["slot",row[t]] += sign*weight
            for v,count in Counter(row[1:t]).items():
                total["weight",v] += sign*weight*count
    assert {k:v%83 for k,v in total.items() if v%83}=={("slot",22):1,("slot",42):82}
print("PASS six independent two-equation certificates")
