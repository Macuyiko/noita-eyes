from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

from importlib.util import module_from_spec,spec_from_file_location

here = Path(__file__).resolve().parent
spec = spec_from_file_location("mixed_endpoint",here/"run.py")
parent = module_from_spec(spec)
spec.loader.exec_module(parent)
HERE,ROOT,TIES = parent.HERE,parent.ROOT,parent.TIES
ties,windows,plant = parent.ties,parent.windows,parent.plant


def solve(rows,start,groups):
    model = cp_model.CpModel()
    back = {(name,t):model.new_bool_var(f"back_{name}_{t}")
            for name,row in rows.items() for t in range(start,len(row))}
    ranks = {}
    for cell,(anchor,final) in windows(rows,start).items():
        d = len(final)
        rank = d-sum(back[x] for x in final)+(82-d)*back[anchor]
        model.add(rank>=1)
        model.add(rank<=81)
        ranks[cell]=rank
    for group in groups:
        for other in group[1:]:
            model.add(back[other]==back[group[0]])
        repeats = [ranks[cell] for cell in group if cell in ranks]
        for other in repeats[1:]:
            model.add(other==repeats[0])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 12
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status),seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result["back"] = {name:[solver.value(back[name,t]) for t in range(start,len(row))]
                          for name,row in rows.items()}
    return result


source = ROOT/"data/corpus.json"
relations = ROOT/"experiments/marker_policy_dependence/result.json"
rows = json.loads(source.read_bytes())["full"]
windows_record = json.loads(relations.read_bytes())["maximal"]
control = ties(windows_record,11,False)
synthetic,_ = plant(rows,1,control)
assert "back" in solve(synthetic,1,control)
results = {}
for start in (1,0):
    for gap in (11,12):
        for trim in (0,1):
            outcome = solve(rows,start,ties(windows_record,gap,trim))
            results[f"{start}_{gap}_{trim}"] = outcome
            print(start,gap,trim,outcome["status"],outcome["seconds"],flush=True)
paths = (source,relations,TIES,HERE/"run.py",HERE/"PROJECTION_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"projection.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
