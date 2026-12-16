from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
relations = root/"experiments/marker_policy_dependence/result.json"
rows = json.loads(source.read_bytes())["full"]
windows = json.loads(relations.read_bytes())["maximal"]


def groups(gap,trim):
    edges = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(windows)
             if not trim or i not in (1,2) for d in range(trim,n)]
    for d in range(trim,24):
        w = d+2*(d>=gap)
        edges.append((("E2",45+d),("E2",80+d),("W1",40+w),("W1",70+w)))
    parent = {}
    def root(cell):
        parent.setdefault(cell,cell)
        while parent[cell]!=cell:
            cell=parent[cell]
        return cell
    for group in edges:
        for cell in group[1:]:
            parent[root(cell)] = root(group[0])
    merged = defaultdict(list)
    for cell in parent:
        merged[root(cell)].append(cell)
    return sorted(map(sorted,merged.values()))


def repeats(start):
    result = {}
    for name,row in rows.items():
        for t in range(start,len(row)):
            prev = next((i for i in range(t-1,start-1,-1) if row[i]==row[t]),None)
            if prev is None:
                continue
            seen = set()
            final = []
            for i in range(t-1,prev,-1):
                if row[i] not in seen:
                    final.append((name,i))
                    seen.add(row[i])
            result[name,t] = ((name,prev),final)
    return result


def core(start,gap,trim):
    model = cp_model.CpModel()
    occurrences = repeats(start)
    active = {}
    rank = {}
    bits = {}
    def get(cell):
        if cell not in bits:
            bits[cell] = model.new_bool_var(str(cell))
        return bits[cell]
    def assumption(kind,items):
        guard = model.new_bool_var(f"guard{len(active)}")
        active[guard.index] = (guard,kind,items)
        return guard
    for cell,(prior,final) in occurrences.items():
        d = len(final)
        rank[cell] = d-sum(get(x) for x in final)+(82-d)*get(prior)
        use = assumption("range",[cell])
        model.add(rank[cell]>=1).only_enforce_if(use)
        model.add(rank[cell]<=81).only_enforce_if(use)
    for group in groups(gap,trim):
        use = assumption("tie",group)
        for cell in group[1:]:
            model.add(get(cell)==get(group[0])).only_enforce_if(use)
        tied = [rank[x] for x in group if x in rank]
        for r in tied[1:]:
            model.add(r==tied[0]).only_enforce_if(use)

    def run(indices):
        model.clear_assumptions()
        model.add_assumptions([active[i][0] for i in indices])
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.max_time_in_seconds = 1
        return solver,solver.solve(model)

    solver,status = run(list(active))
    assert status==cp_model.INFEASIBLE
    subset = solver.sufficient_assumptions_for_infeasibility()
    for i in list(subset):
        trial = [j for j in subset if j!=i]
        if run(trial)[1]==cp_model.INFEASIBLE:
            subset=trial
    return [{"kind":active[i][1],"cells":active[i][2]} for i in subset]


def verify(start,certificate):
    repeated = repeats(start)
    variables = set()
    tests = []
    for item in certificate:
        cells = item["cells"]
        rank_cells = [x for x in cells if x in repeated]
        if item["kind"]=="tie":
            variables.update(cells)
        for cell in rank_cells:
            prior,final = repeated[cell]
            variables.add(prior)
            variables.update(final)
        tests.append((item["kind"],cells,rank_cells))
    if len(variables)>20:
        return len(variables),False
    order = sorted(variables)
    for values in product((0,1),repeat=len(order)):
        bits = dict(zip(order,values))
        def rank(cell):
            prior,final = repeated[cell]
            back = sum(bits[x] for x in final)
            return (82 if bits[prior] else len(final))-back
        passes = True
        for kind,cells,rank_cells in tests:
            if kind=="range":
                passes &= 1<=rank(cells[0])<=81
            else:
                passes &= len({bits[x] for x in cells})==1
                passes &= len({rank(x) for x in rank_cells})<=1
            if not passes:
                break
        assert not passes
    return len(variables),True


results = {}
for start,gap,trim in product((1,0),(11,12),(0,1)):
    found = core(start,gap,trim)
    size,audited = verify(start,found)
    results[f"{start}_{gap}_{trim}"] = dict(core=found,bits=size,truth_table=audited)
    print(start,gap,trim,len(found),size,audited,flush=True)
paths = (source,relations,here/"PROJECTION_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"core.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
