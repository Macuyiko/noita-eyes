import hashlib
from itertools import combinations
import json
from pathlib import Path
import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
for name,digest in r["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = {p["name"]:p["groups"] for p in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}
anchors = json.loads((root/"experiments/caboose_origin_certificate/result.json").read_bytes())["anchors"]
seen = {}
for n,row in rows.items():
    used = set()
    for t,v in enumerate(row[1:],1):
        if v not in used:
            seen[n,t] = v
        used.add(v)
columns = [sorted({seen[n,t+k] for n,t in (x["cell"] for x in anchors) if (n,t+k) in seen})
           for k in range(9)]
assert columns==r["caboose"]
heavy = [set(g) for g in columns if len(g)>=3]
assert len(set.union(*heavy))==sum(map(len,heavy))
assert sum(len(g)-1 for g in heavy)==len(r["pool"])==9
checks = 0
for p,cases in r["policies"].items():
    for branch in cases:
        selected = {("E4",t) for t in branch["cover"]}
        gs = [{(n,t+1) for n,t in g} for g in policies[p]]
        demands = [sorted({seen[c] for c in g if c in seen}) for g in gs if not selected&g]
        demands = [g for g in demands if len(g)>=3]
        assert demands==branch["demands"]
        chosen = set(branch["pool"])
        assert all(len(set(g)-chosen)<=1 for g in demands)
        flags = {v:z3.Bool(f"v{v}") for v in set().union(*map(set,demands))}
        solver = z3.Solver()
        solver.add(*(z3.AtMost(*(z3.Not(flags[v]) for v in g),1) for g in demands))
        solver.add(z3.AtMost(*flags.values(),len(chosen)-1))
        assert solver.check()==z3.unsat
        checks += 1
print("PASS disjoint Caboose demands and",checks,"independent minimum-pool decisions")
