import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

import z3

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from experiments.reservoir_conflict_core.run import build

files=["data/corpus.json","experiments/xgak_policy_closure/result.json",
       "experiments/release_head_words/hidden.json","experiments/reservoir_conflict_core/run.py",
       "experiments/reservoir_conflict_core/BRANCH_PLAN.md","experiments/reservoir_conflict_core/branches.py"]
corpus,p,h=[json.loads((root/f).read_bytes()) for f in files[:3]]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
groups=next(p["groups"] for p in p["policies"] if p["name"]=="full139")
available=set(range(83))-set(h["results"]["full139"]["hidden"])
results=[]
for size in (1,2):
    for depths in combinations((2,5,9,20,24),size):
        solver,flags,mapping=build(rows,groups,available)
        solver.set(timeout=5000)
        solver.add(*(v if k.startswith("g") or mapping[k] in depths else z3.Not(v) for k,v in flags.items()))
        status=solver.check()
        results.append(dict(branches=depths,status=str(status)))
        print(depths,status,flush=True)
    if any(c["status"]=="unsat" for c in results):
        break
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"branches.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
