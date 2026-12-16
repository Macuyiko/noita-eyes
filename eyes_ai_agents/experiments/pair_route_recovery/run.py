from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.visible_hidden_routes.run import constraints,closure,replay

FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/pair_route_recovery/PLAN.md","experiments/pair_route_recovery/run.py",
         "experiments/visible_hidden_routes/run.py"]


def solve(rows,width,threshold,seconds):
    bits = (width-1).bit_length()
    features = {(n,t):(row[t-1] if t else -1,v) for n,row in rows.items() for t,v in enumerate(row)}
    req = constraints(rows,features)
    representative,_ = closure(features,req)
    used_features = sorted(set(representative.values()))
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=seconds*1000)
    route = {key:z3.BitVec(f"r{i}",bits) for i,key in enumerate(used_features)}
    hidden = [z3.Bool(f"h{v}") for v in range(width)]
    solver.add(*(z3.ULE(x,width-1) for x in route.values()))
    first = defaultdict(set)
    for n,row in rows.items():
        seen = set()
        prior = set()
        for t,v in enumerate(row):
            if v not in seen:
                first[v].add(frozenset(prior))
                seen.add(v)
            prior.add(representative[features[n,t]])
    for v in range(width):
        solver.add(hidden[v]==z3.Or(*(x==v for x in route.values())))
        for keys in first[v]:
            if not any(other<keys for other in first[v]):
                solver.add(z3.Implies(hidden[v],z3.Or(*(route[k]==v for k in sorted(keys)))))
    for a,b in req:
        target = representative[a]
        options = sorted({representative[x] for x in b})
        if target not in options:
            solver.add(z3.Or(*(route[target]==route[x] for x in options)))
    solver.add(z3.AtLeast(*hidden,threshold))
    print("compiled",width,len(features),len(representative),len(route),len(solver.assertions()),flush=True)
    start = time.monotonic()
    status = solver.check()
    report = dict(status=str(status),seconds=time.monotonic()-start,contexts=len(representative),
                  contracted=len(route),assertions=len(solver.assertions()),threshold=threshold)
    if status==z3.unknown:
        report["reason"] = solver.reason_unknown()
    if status==z3.sat:
        m = solver.model()
        lookup = {k:m.eval(route[v],model_completion=True).as_long() for k,v in representative.items()}
        routes = {c:lookup[k] for c,k in features.items()}
        hidden_key = {v:v for v in set(routes.values())}
        assert len(hidden_key)>=threshold
        paths = replay(rows,routes,hidden_key,width)
        report.update(lookup=[[a,b,v] for (a,b),v in sorted(lookup.items())],paths=paths)
    return report


def main():
    pos = solve({"a":[0,1,2,0,1,3]},4,2,5)
    assert pos["status"]=="sat"
    neg = solve({"a":[0,1,2,0,1,3]},4,3,5)
    assert neg["status"]=="unsat"
    corpus,policy = [json.loads((ROOT/p).read_bytes()) for p in FILES[:2]]
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027 and set().union(*map(set,rows.values()))==set(range(83))
    target = solve(rows,83,46,120)
    if target["status"]=="sat":
        heads = target["paths"]
        target["alignment"] = {p["name"]:sum(len({heads[n][t] for n,t in g})==1 for g in p["groups"])
                               for p in policy["policies"]}
    print("target",target["status"],target["seconds"],flush=True)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,positive=pos,negative=neg,target=target,
                                                   z3=z3.get_version_string()),indent=2)+"\n")


if __name__=="__main__":
    main()
