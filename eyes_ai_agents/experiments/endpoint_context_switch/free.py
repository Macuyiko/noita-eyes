from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
tie_source = root/"experiments/finite_permutation_state/run.py"
sys.path.insert(0,str(tie_source.parent))
from run import ties


def solve(rows,start,groups,interior):
    model = cp_model.CpModel()
    front = {(name,t):model.new_bool_var(f"F_{name}_{t}")
             for name,row in rows.items() for t in range(start,len(row))}
    rank = {}
    for name,row in rows.items():
        for t in range(start,len(row)):
            p = next((i for i in range(t-1,start-1,-1) if row[i]==row[t]),None)
            if p is None:
                continue
            last = {max(i for i in range(p+1,t) if row[i]==x) for x in set(row[p+1:t])}
            score = sum(front[name,i] for i in last)+(82-len(last))*(1-front[name,p])
            if interior:
                model.add(score>=1)
                model.add(score<=81)
            rank[name,t] = score
    for group in groups:
        shared = [rank[cell] for cell in group if cell in rank]
        for other in shared[1:]:
            model.add(other==shared[0])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        bits = {cell:solver.value(var) for cell,var in front.items()}
        scores = {}
        for name,row in rows.items():
            deck = list(range(83))
            seen = set()
            for t in range(start,len(row)):
                eye = row[t]
                at = deck.index(eye)
                if eye in seen:
                    scores[name,t]=at
                    assert not interior or 1<=at<=81
                seen.add(eye)
                deck.pop(at)
                deck.insert(0 if bits[name,t] else len(deck),eye)
        assert all(len({scores[x] for x in group if x in scores})<=1 for group in groups)
        out["bits"] = {name:[bits[name,t] for t in range(start,len(row))]
                       for name,row in rows.items()}
    return out


source = root/"data/corpus.json"
relations = root/"experiments/marker_policy_dependence/result.json"
base = here/"result.json"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
windows = json.loads(relations.read_bytes())["maximal"]
plant = json.loads(base.read_bytes())["control_rows"]
assert "bits" in solve(plant,1,ties(windows,11,False),True)
results = {}
for start,gap,trim,interior in product((0,1),(11,12),(0,1),(0,1)):
    result = solve(rows,start,ties(windows,gap,trim),interior)
    results[f"{start}_{gap}_{trim}_{interior}"] = result
    print(start,gap,trim,interior,result["status"],flush=True)
paths = (source,relations,base,tie_source,here/"FREE_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"free.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
