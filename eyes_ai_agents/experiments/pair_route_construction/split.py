from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.pair_route_construction.run import problem,setbits
from experiments.visible_hidden_routes.run import replay,constraints

files = ["data/corpus.json","experiments/pair_route_construction/result.json",
         "experiments/pair_route_construction/run.py","experiments/pair_route_construction/SPLIT_PLAN.md",
         "experiments/pair_route_construction/split.py","experiments/visible_hidden_routes/run.py"]
corpus,base = [json.loads((ROOT/p).read_bytes()) for p in files[:2]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
features,keys,returns,initial = problem(rows)
lookup = {(a,b):v for a,b,v in base["target"]["lookup"]}
groups = defaultdict(int)
for k,bit in keys.items():
    groups[lookup[k]] |= bit
assert len(groups)==45
decisions = []
candidate = None
for old,mask in sorted(groups.items(),key=lambda x:(-x[1].bit_count(),x[0])):
    allowed = [v for v in sorted(initial) if v not in groups and all(q&mask for q in initial[v])]
    if not allowed:
        continue
    flags = {b:z3.Bool(f"g{i}") for i,b in enumerate(setbits(mask))}
    solver = z3.Solver()
    solver.set(timeout=1000)
    for b,flag in flags.items():
        for options in returns.get(b,()):
            choices = [flags[x] for x in setbits(mask&options)]
            solver.add(z3.Implies(flag,z3.Or(*choices)))
            solver.add(z3.Implies(z3.Not(flag),z3.Or(*(z3.Not(x) for x in choices))))
    for q in initial[old]:
        solver.add(z3.Or(*(z3.Not(flags[b]) for b in setbits(q&mask))))
    for new in allowed:
        status = solver.check(*(z3.Or(*(flags[b] for b in setbits(q&mask))) for q in initial[new]))
        decisions.append([old,new,str(status)])
        if status!=z3.sat:
            continue
        model = solver.model()
        subset = sum(b for b,x in flags.items() if z3.is_true(model.eval(x,model_completion=True)))
        key = {k:(new if b&subset else lookup[k]) for k,b in keys.items()}
        destinations = {c:key[k] for c,k in features.items()}
        hidden = {v:v for v in set(key.values())}
        assert len(hidden)==46 and not constraints(rows,destinations)
        candidate = dict(old=old,new=new,lookup=[[a,b,v] for (a,b),v in sorted(key.items())],
                         paths=replay(rows,destinations,hidden,83),hidden=sorted(hidden))
        break
    if candidate:
        break
print("decisions",len(decisions),"candidate",None if candidate is None else (candidate["old"],candidate["new"]),flush=True)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"split.json").write_text(json.dumps(dict(hashes=hashes,decisions=decisions,candidate=candidate),indent=2)+"\n")
