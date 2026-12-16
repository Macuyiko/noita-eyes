from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
REL = ROOT/"experiments/marker_policy_dependence/result.json"
CONTROL = ROOT/"experiments/two_endpoint_deck/result.json"


def groups(registered,gap,family):
    result = []
    if family!="caboose":
        result.extend([(a,p+d),(b,q+d)] for i,(a,p,b,q,n) in enumerate(registered)
                      if i not in (1,2) for d in range(1,n))
    if family!="registered":
        for d in range(1,24):
            w = d+2*(d>=gap)
            result.append([("E2",45+d),("E2",80+d),("W1",40+w),("W1",70+w)])
    return result


def solve(rows,start,selected):
    model = cp_model.CpModel()
    end = {(name,t):model.new_bool_var(f"end_{name}_{t}") for name,row in rows.items()
           for t in range(start,len(row))}
    rank = {}
    for name,row in rows.items():
        latest = {}
        for t in range(start,len(row)):
            label = row[t]
            if label in latest:
                p = latest[label]
                moved = [(name,j) for j in latest.values() if j>p]
                d = len(moved)
                expression = d-sum(end[cell] for cell in moved)+(82-d)*end[name,p]
                model.add(expression>=1)
                model.add(expression<=81)
                rank[name,t] = expression
            latest[label] = t
    decisions = []
    for i,group in enumerate(selected):
        keep = model.new_bool_var(f"keep_{i}")
        for cell in group[1:]:
            model.add(end[cell]==end[group[0]]).only_enforce_if(keep)
        observed = [rank[cell] for cell in group if cell in rank]
        for r in observed[1:]:
            model.add(r==observed[0]).only_enforce_if(keep)
        decisions.append(keep)
    model.maximize(sum(decisions))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status),seconds=solver.wall_time,groups=len(selected))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result["removed"] = [i for i,keep in enumerate(decisions) if not solver.value(keep)]
        result["removal_lower_bound"] = len(selected)-int(solver.best_objective_bound)
        result["end"] = {name:[solver.value(end[name,t]) for t in range(start,len(row))]
                         for name,row in rows.items()}
    return result


def main():
    rows = json.loads(CORPUS.read_bytes())["full"]
    registered = json.loads(REL.read_bytes())["maximal"]
    assert sum(map(len,rows.values()))==1036
    control = json.loads(CONTROL.read_bytes())["plant_rows"]
    control_result = solve(control,1,groups(registered,11,"joint"))
    assert control_result.get("removed")==[]
    results = {}
    for start,gap,family in product((1,0),(11,12),("registered","caboose","joint")):
        result = solve(rows,start,groups(registered,gap,family))
        results[f"{start}_{gap}_{family}"] = result
        print(start,gap,family,result["status"],len(result.get("removed",[])),
              result.get("removal_lower_bound"),flush=True)
    paths = (CORPUS,REL,CONTROL,HERE/"PLAN.md",Path(__file__))
    hashes = {str(path.relative_to(ROOT)):sha256(path.read_bytes()).hexdigest() for path in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
        control=control_result),indent=2)+"\n")


if __name__=="__main__":
    main()
