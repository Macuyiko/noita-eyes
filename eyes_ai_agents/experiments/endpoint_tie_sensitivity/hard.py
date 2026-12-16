from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from ortools.sat.python import cp_model

from run import HERE,ROOT,CORPUS,REL,CONTROL,groups


def check(rows,start,ties):
    model = cp_model.CpModel()
    back = {(name,t):model.new_bool_var(f"b_{name}_{t}") for name,row in rows.items()
            for t in range(start,len(row))}
    ranks = {}
    for name,row in rows.items():
        seen = {}
        for t in range(start,len(row)):
            eye = row[t]
            if eye in seen:
                p = seen[eye]
                last_moves = {row[j]:j for j in range(p+1,t)}
                count = len(last_moves)
                back_moves = sum(back[name,j] for j in last_moves.values())
                rank = model.new_int_var(1,81,f"r_{name}_{t}")
                model.add(rank==count-back_moves+(82-count)*back[name,p])
                ranks[name,t] = rank
            seen[eye] = t
    for group in ties:
        for cell in group[1:]:
            model.add(back[cell]==back[group[0]])
        known = [ranks[cell] for cell in group if cell in ranks]
        for rank in known[1:]:
            model.add(rank==known[0])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 2
    status = solver.solve(model)
    return solver.status_name(status)


rows = json.loads(CORPUS.read_bytes())["full"]
windows = json.loads(REL.read_bytes())["maximal"]
plant = json.loads(CONTROL.read_bytes())["plant_rows"]
assert check(plant,1,groups(windows,11,"joint")) in ("OPTIMAL","FEASIBLE")
results = {}
for start,gap in product((1,0),(11,12)):
    choices = {name:groups(windows,gap,name) for name in ("registered","caboose","joint")}
    choices["none"] = []
    choices["caboose_e2"] = [g[:2] for g in choices["caboose"]]
    choices["caboose_w1"] = [g[2:] for g in choices["caboose"]]
    for i,(a,p,b,q,n) in enumerate(windows):
        if i not in (1,2):
            choices[f"window_{i}"] = [((a,p+d),(b,q+d)) for d in range(1,n)]
    out = {name:check(rows,start,ties) for name,ties in choices.items()}
    results[f"{start}_{gap}"] = out
    print(start,gap,out,flush=True)
paths = (CORPUS,REL,CONTROL,HERE/"HARD_PLAN.md",HERE/"run.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"hard.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
