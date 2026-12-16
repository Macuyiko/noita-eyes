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
         "experiments/caboose_flanks/continuation.json",
         "experiments/pair_route_equal_heads/PLAN.md","experiments/pair_route_equal_heads/run.py",
         "experiments/visible_hidden_routes/run.py"]


def solve(rows,groups,width,threshold,timeout):
    bits = width.bit_length()
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=timeout*1000)
    features = {(n,t):(row[t-1] if t else -1,v) for n,row in rows.items() for t,v in enumerate(row)}
    req = constraints(rows,features)
    representatives,_ = closure(features,req)
    route = {k:z3.BitVec(f"r{i}",bits) for i,k in enumerate(sorted(set(representatives.values())))}
    lookup = {k:route[q] for k,q in representatives.items()}
    choice = {c:lookup[k] for c,k in features.items()}
    solver.add(*(z3.ULT(x,width) for x in route.values()))
    hidden = [z3.Bool(f"h{i}") for i in range(width)]
    for i,flag in enumerate(hidden):
        solver.add(flag==z3.Or(*(x==i for x in route.values())))
    solver.add(z3.AtLeast(*hidden,threshold))
    heads = {c:z3.BitVec(f"p{i}",bits) for i,c in enumerate(features)}
    absent = z3.BitVecVal(width,bits)
    for n,row in rows.items():
        last = {}
        for t,v in enumerate(row):
            earlier = last.get(v)
            dest = z3.BitVecVal(v,bits) if earlier is None else choice[n,earlier]
            at = absent
            keys = set()
            # First matching context determines the release. Remove later visits
            # of the same context without changing the order of distinct ones.
            options = []
            for j in range(0 if earlier is None else earlier+1,t):
                key = representatives[features[n,j]]
                if key not in keys:
                    options.append((key,j))
                    keys.add(key)
            for key,j in reversed(options):
                at = z3.If(route[key]==dest,heads[n,j],at)
            position = z3.If(hidden[v],at,v) if earlier is None else at
            solver.add(heads[n,t]==position,heads[n,t]!=absent)
            last[v] = t
    for g in groups:
        solver.add(*(heads[tuple(g[0])]==heads[tuple(c)] for c in g[1:]))
    print("compiled",width,len(route),len(heads),len(solver.assertions()),flush=True)
    start = time.monotonic()
    status = solver.check()
    out = dict(status=str(status),seconds=time.monotonic()-start,
               routes=len(route),heads=len(heads),assertions=len(solver.assertions()))
    if status==z3.unknown:
        out["reason"] = solver.reason_unknown()
    if status==z3.sat:
        model = solver.model()
        key = {c:model.eval(v,model_completion=True).as_long() for c,v in lookup.items()}
        hubs = {v:v for v in set(key.values())}
        paths = replay(rows,{c:key[k] for c,k in features.items()},hubs,width)
        assert len(hubs)>=threshold
        assert all(paths[n][t]==model.eval(h,model_completion=True).as_long() for (n,t),h in heads.items())
        assert all(len({paths[n][t] for n,t in g})==1 for g in groups)
        out.update(lookup=[[a,b,v] for (a,b),v in sorted(key.items())],paths=paths)
    return out


def main():
    pos = solve({"a":[0,1,2,0,1,3]},[[("a",0),("a",2)]],4,1,5)
    assert pos["status"]=="sat"
    neg = solve({"a":[0,1],"b":[1,0]},[[("a",0),("b",0)]],4,1,5)
    assert neg["status"]=="unsat"
    corpus,policy,caboose = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    assert 12 in {c["boundary"] for c in caboose["cases"]}
    groups = {"full139":next(p["groups"] for p in policy["policies"] if p["name"]=="full139"),
              "caboose":[[(n,t+k-1+2*(n=="W1" and k>=12)) for n,t in
                          (("E2",45),("E2",80),("W1",40),("W1",70))] for k in range(24)]}
    result = {}
    for name,policy in groups.items():
        result[name] = dict(groups=policy,**solve(rows,policy,83,46,45))
        print(name,result[name]["status"],result[name]["seconds"],flush=True)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,positive=pos,negative=neg,
                                                   results=result,z3=z3.get_version_string()),indent=2)+"\n")


if __name__=="__main__":
    main()
