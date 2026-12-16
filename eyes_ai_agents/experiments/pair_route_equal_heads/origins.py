import hashlib
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/pair_route_construction/split.json",
         "experiments/pair_route_equal_heads/ORIGIN_PLAN.md",
         "experiments/pair_route_equal_heads/origins.py"]
corpus,policy,witness = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036 and {r[1] for r in rows.values()}=={66}
first = {(n,v):row.index(v,1) for n,row in rows.items() for v in set(row[1:])}
policies = {p["name"]:p["groups"] for p in policy["policies"]
            if p["name"] in ("full139","P4","P4_data")}
policies["caboose"] = [[(n,t+k-1+2*(n=="W1" and k>=12)) for n,t in
                       (("E2",45),("E2",80),("W1",40),("W1",70))] for k in range(24)]
old = set(witness["candidate"]["hidden"])
h = [z3.Bool(f"h{i}") for i in range(83)]
results = {}
for name,groups in policies.items():
    demand = []
    for g in groups:
        eyes = {rows[n][t+1] for n,t in g if first[n,rows[n][t+1]]==t+1}
        if len(eyes)>1:
            demand.append(sorted(eyes))
    requirements = [z3.Not(h[66])]+[z3.AtMost(*(z3.Not(h[v]) for v in eyes),1) for eyes in demand]
    out = {}
    for mode in ("minimum","repair"):
        solver = z3.Optimize()
        solver.set(timeout=5000)
        solver.add(*requirements)
        if mode=="repair":
            solver.add(z3.PbEq([(v,1) for v in h],46))
            objective = z3.Sum(*(z3.If(h[v],1,0) for v in range(83) if v not in old))
        else:
            objective = z3.Sum(*(z3.If(v,1,0) for v in h))
        goal = solver.minimize(objective)
        status = solver.check()
        info = dict(status=str(status))
        if status==z3.sat:
            val = solver.lower(goal).as_long()
            assert val==solver.upper(goal).as_long()
            model = solver.model()
            selected = [v for v in range(83) if z3.is_true(model.eval(h[v],model_completion=True))]
            assert all(len(set(eyes)-set(selected))<=1 for eyes in demand)
            info.update(value=val,hidden=selected)
        out[mode] = info
    results[name] = dict(demands=demand,**out)
    print(name,len(demand),out,flush=True)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
(HERE/"origins.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
