from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
relations = root/"experiments/marker_policy_dependence/result.json"
rows = json.loads(source.read_bytes())["full"]
maximal = json.loads(relations.read_bytes())["maximal"]
saved = json.loads((here/"result.json").read_bytes())
assert saved["plant"]["status"] in ("OPTIMAL","FEASIBLE")
for path,digest in saved["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest


def formula(start,gap,trim):
    solver = z3.Solver()
    solver.set(timeout=10000)
    front = {}
    rank = {}
    for name,row in rows.items():
        for t in range(start,len(row)):
            front[name,t] = z3.Bool(f"front_{name}_{t}")
            rank[name,t] = z3.Int(f"rank_{name}_{t}")
            solver.add(rank[name,t]>=1,rank[name,t]<=81)
        for t in range(start,len(row)):
            prior = [i for i in range(start,t) if row[i]==row[t]]
            if not prior:
                continue
            p = max(prior)
            final = {max(i for i in range(p+1,t) if row[i]==eye) for eye in set(row[p+1:t])}
            toward_front = sum(z3.If(front[name,i],1,0) for i in final)
            toward_back = len(final)-toward_front
            solver.add(rank[name,t]==z3.If(front[name,p],toward_front,82-toward_back))
    groups = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(maximal)
              if not trim or i not in (1,2) for d in range(trim,n)]
    for d in range(trim,24):
        w = d+2*(d>=gap)
        groups.append((("E2",45+d),("E2",80+d),("W1",40+w),("W1",70+w)))
    for group in groups:
        for other in group[1:]:
            solver.add(front[other]==front[group[0]],rank[other]==rank[group[0]])
    return solver


out = {}
for start,gap,trim in product((1,0),(11,12),(0,1)):
    status = formula(start,gap,trim).check()
    out[f"{start}_{gap}_{trim}"] = str(status)
    print(start,gap,trim,status,flush=True)
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")
