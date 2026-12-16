from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT/"data/corpus.json"
PANELS = json.loads(SOURCE.read_bytes())["full"]
assert sum(map(len,PANELS.values()))==1036
ROW = PANELS["W1"]
PAIRS = ((60,90),(61,91))
OCC = {}
for t in range(20,92):
    prev = next((j for j in range(t-1,19,-1) if ROW[j]==ROW[t]),None)
    if prev is not None:
        last = sorted({ROW[j]:j for j in range(prev+1,t)}.values())
        OCC[t] = prev,last


def solve(conditions,pairs):
    model = cp_model.CpModel()
    front = {i:model.new_bool_var(f"f{i}") for i in range(20,92)}
    rank = {}
    for t,(prev,last) in OCC.items():
        rank[t] = sum(front[j] for j in last)+(82-len(last))*(1-front[prev])
    for t in conditions:
        model.add(rank[t]>=1)
        model.add(rank[t]<=81)
    for a,b in pairs:
        model.add(rank[a]==rank[b])
        model.add(front[a]==front[b])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 2
    return solver.status_name(solver.solve(model))


assert solve(OCC,PAIRS)=="INFEASIBLE"
assert all(solve(OCC,[pair])=="OPTIMAL" for pair in PAIRS)
core = list(OCC)
for t in list(core):
    trial = [j for j in core if j!=t]
    if solve(trial,PAIRS)=="INFEASIBLE":
        core = trial
status = [solve([j for j in core if j!=t],PAIRS) for t in core]
assert solve(core,PAIRS)=="INFEASIBLE"
print("core",core,status)
paths = (SOURCE,HERE/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
result = dict(core=core,status=status,pairs=PAIRS,hashes=hashes,
              equations={t:OCC[t] for t in set(core)|{60,61,90,91}})
(HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")
