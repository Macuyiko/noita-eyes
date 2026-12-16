import hashlib
from itertools import combinations,product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for name,digest in report["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]
for name,case in report["results"].items():
    witness, = case
    cells = {(n,t) for n,t in witness["raw"]}
    groups = next(x["groups"] for x in policies if x["name"]==name)
    assert any(cells=={(n,t+1) for n,t in g} for g in groups)
    assert {v for n,t,v in witness["first"]}=={6,36,41,47,71}
    for n,t,v in witness["first"]:
        assert (n,t) in cells and rows[n].index(v,1)==t
    assert len(witness["fixed_covers"])==4
    assert all(all(("E4",t) not in cells for t in c) for c in witness["fixed_covers"])
max_origins = 0
for partners in product(range(3,6),repeat=3):
    for a,b in combinations(range(6),2):
        for h in range(3):
            origins = {h}
            before = set()
            while before!=origins:
                before = origins.copy()
                origins.update(p for i,p in enumerate(partners) if i in before)
                if a in before:
                    origins.add(b)
                if b in before:
                    origins.add(a)
            max_origins = max(max_origins,len(origins))
assert max_origins==4
print("PASS three raw certificates and exhaustive six-slot directed-graph control")
