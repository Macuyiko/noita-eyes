from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
prior = root/"experiments/chaocipher_slots/result.json"
tie_path = root/"experiments/finite_permutation_state/run.py"
sys.path.insert(0,str(tie_path.parent))
from run import ties


def rotate(xs,p):
    return xs[p:]+xs[:p]


def move(p,r):
    d = (p-r)%83
    return (r+(43 if d==1 else d+1 if 2<=d<=41 else d+2))%83


def gap_ok(active):
    return all((b-a)%83>=4 for a,b in zip(active,active[1:]+active[:1]))


def control():
    active = [0,4,8,12,22,39,51,63,75]
    rng = Random(546)
    L,R = list(range(83)),list(range(83))
    position = list(range(83))
    raw = [0]
    trace = {}
    for t in range(1,150):
        r = rng.choice(active)
        index = R.index(r)
        L = rotate(L,index)
        c = L[0]
        assert position[c]==r
        raw.append(c)
        trace["P",t]=r
        L.insert(41,L.pop(1))
        R = rotate(R,(index+1)%83)
        R.insert(82,R.pop(2))
        position = [move(p,r) for p in position]
    return {"P":raw},trace


def windows(rows):
    return [(name,p,t) for name,row in rows.items() for t in range(3,len(row))
            for p in range(max(1,t-3),t-1) if row[p]==row[t]]


def solve(rows,groups,fixed=None):
    model = cp_model.CpModel()
    active = [model.new_bool_var(f"a{i}") for i in range(83)]
    for i in range(83):
        model.add(sum(active[(i+j)%83] for j in range(4))<=1)
    events = {}
    cases = windows(rows)
    for name,p,t in cases:
        for j in range(p,t+1):
            cell = name,j
            if cell not in events:
                x = events[cell] = model.new_int_var(0,82,f"read_{name}_{j}")
                model.add_element(x,active,1)
                if fixed:
                    model.add(x==fixed[cell])
        if t-p==2:
            model.add_modulo_equality(events[name,t],events[name,p]+4,83)
        else:
            # For each step after the first, the token's current
            # position relative to the chosen read determines drift.
            start = model.new_int_var(0,82,f"start_{name}_{p}_{t}")
            model.add_modulo_equality(start,events[name,p]+2,83)
            pos = start
            for j in range(p+1,t):
                relative = model.new_int_var(0,82,f"relative_{name}_{p}_{t}_{j}")
                intermediate = model.new_int_var(1,165,f"arg_{name}_{p}_{t}_{j}")
                model.add(intermediate==pos-events[name,j]+83)
                model.add_modulo_equality(relative,intermediate,83)
                advance = model.new_int_var(1,42,f"advance_{name}_{p}_{t}_{j}")
                model.add_element(relative,[42 if d==1 else 1 if 2<=d<=41 else 2
                                            for d in range(83)],advance)
                after = model.new_int_var(0,82,f"after_{name}_{p}_{t}_{j}")
                total = model.new_int_var(1,124,f"sum_{name}_{p}_{t}_{j}")
                model.add(total==pos+advance)
                model.add_modulo_equality(after,total,83)
                pos = after
            model.add(pos==events[name,t])
    for group in groups:
        present = [events[cell] for cell in group if cell in events]
        for x in present[1:]:
            model.add(x==present[0])
    if not fixed:
        model.add(next(iter(events.values()))==0)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    out = dict(status=solver.status_name(status),seconds=solver.wall_time,windows=cases)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        mapped = {cell:solver.value(x) for cell,x in events.items()}
        sites = sorted(set(mapped.values()))
        assert len(sites)==1 or gap_ok(sites)
        for name,p,t in cases:
            at = mapped[name,p]
            for j in range(p,t):
                at = move(at,mapped[name,j])
            assert at==mapped[name,t]
        out["read"] = [[*key,value] for key,value in mapped.items()]
    return out


source = root/"data/corpus.json"
relations = root/"experiments/marker_policy_dependence/result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = json.loads(relations.read_bytes())["maximal"]
expected = json.loads(prior.read_bytes())["results"]["82"]
for k in (2,3):
    occupancy = {min(tuple(sorted((p-a)%83 for p in active)) for a in active)
                 for tail in combinations(range(1,83),k-1)
                 if gap_ok(active:=[0,*tail])}
    assert len(occupancy)==expected[str(k)]["safe"]
plant,trace = control()
gate = solve(plant,[],trace)
assert "read" in gate
results = {}
for name,groups in [("none",[])]+[(f"{gap}_{trim}",ties(rows,gap,trim))
                                for gap in (11,12) for trim in (0,1)]:
    entry = solve(raw,groups)
    results[name] = entry
    print(name,entry["status"],len(entry["windows"]),entry["seconds"],flush=True)
paths = (source,prior,relations,tie_path,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
    control=gate),indent=2)+"\n")
