import hashlib
import json
from pathlib import Path
import sys

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.visible_hidden_routes.run import constraints,closure,slots,replay

files = ["data/corpus.json","experiments/visible_hidden_routes/result.json",
         "experiments/visible_hidden_routes/TWO_PLAN.md",
         "experiments/visible_hidden_routes/two.py","experiments/visible_hidden_routes/run.py"]
corpus = json.loads((ROOT/files[0]).read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
def digits(v):
    return (v//25,v//5%5,v%5)
data = {(n,t):((-1,-1,-1) if t==0 else digits(row[t-1]))+digits(v)+(t%2,)
        for n,row in rows.items() for t,v in enumerate(row)}
results = []
for mask in range(128):
    if mask.bit_count()!=2:
        continue
    keys = {c:tuple(v for i,v in enumerate(d) if mask>>i&1) for c,d in data.items()}
    req = constraints(rows,keys)
    mapping,_ = closure(keys,req)
    classes = sorted(set(mapping.values()))
    index = {v:i for i,v in enumerate(classes)}
    look = {k:index[v] for k,v in mapping.items()}
    solver = z3.Solver()
    solver.set(timeout=5000)
    route = [z3.Int(f"r{i}") for i in range(len(classes))]
    active = [v==i for i,v in enumerate(route)]
    for i,v in enumerate(route):
        solver.add(0<=v,v<=i)
        for j in range(i):
            solver.add(z3.Implies(v==j,active[j]))
    for a,b in req:
        solver.add(z3.Or(*(route[look[a]]==route[look[v]] for v in b)))
    lower,upper = 1,len(classes)
    best = [0]*len(classes)
    decisions = []
    while lower<upper:
        target = (lower+upper+1)//2
        status = solver.check(z3.AtLeast(*active,target))
        decisions.append([target,str(status)])
        if status==z3.sat:
            model = solver.model()
            best = [model.eval(v).as_long() for v in route]
            lower = len(set(best))
        elif status==z3.unsat:
            upper = target-1
        else:
            break
    routes = {c:best[look[k]] for c,k in keys.items()}
    assert not constraints(rows,routes)
    hidden = slots(rows,routes,83)
    path = replay(rows,routes,hidden,83) if hidden is not None else None
    print(mask,lower,upper,len(hidden) if hidden is not None else None,flush=True)
    results.append(dict(mask=mask,lower=lower,upper=upper,decisions=decisions,
                        lookup=[[k,best[i]] for k,i in sorted(look.items())],hidden=hidden,paths=path))
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"two.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
