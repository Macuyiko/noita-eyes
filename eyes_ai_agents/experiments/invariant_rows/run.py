"""Equal-size invariant partitions with arbitrary within-block bijections."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/"experiments/product_action"))
from run import pair_bounds

SIZES = (2,3,4,6,7,12,14,21,28,42)


def graph_peel(bounds, width):
    # The dummy has no constraints and is included as a possible partner.
    incompatible = [set() for _ in range(84)]
    for (a,b), size in bounds.items():
        if size > width:
            incompatible[a].add(b)
            incompatible[b].add(a)
    deficient = [a for a, neighbors in enumerate(incompatible)
                 if 83-len(neighbors) < width-1]
    # A full partition covers every label, so a deficient label suffices.
    return deficient, incompatible


def solve(maps, bounds, width):
    rows = 84//width
    deficient, incompatible = graph_peel(bounds,width)
    if deficient:
        label = deficient[0]
        return dict(status="DEGREE_EXCLUDED", label=label,
                    compatible=sorted(set(range(84))-incompatible[label]-{label}))
    order = sorted(range(84),key=lambda a:(-len(incompatible[a]),a))
    model = cp_model.CpModel()
    block = [model.new_int_var(0,rows-1,f"b{x}") for x in range(84)]
    counts = [[] for _ in range(rows)]
    largest = 0
    for i,a in enumerate(order):
        for j in range(min(i+1,rows)):
            member = model.new_bool_var(f"at_{a}_{j}")
            model.add(block[a] == j).only_enforce_if(member)
            model.add(block[a] != j).only_enforce_if(member.Not())
            counts[j].append(member)
        model.add(block[a] <= largest + (i > 0))
        new_largest = model.new_int_var(0,min(i,rows-1),f"max_{i}")
        model.add_max_equality(new_largest,[largest,block[a]])
        largest = new_largest
    for count in counts:
        model.add(sum(count) == width)
    for a, neighbors in enumerate(incompatible):
        for b in neighbors:
            if a < b:
                model.add(block[a] != block[b])
    actions = []
    for i,edges in enumerate(maps):
        p = [model.new_int_var(0,rows-1,f"p{i}_{j}") for j in range(rows)]
        actions.append(p)
        model.add_all_different(p)
        for a,b in edges:
            model.add_element(block[a],p,block[b])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 8
    state = solver.solve(model)
    result = dict(status=solver.status_name(state),seconds=solver.wall_time,
                  conflicts=solver.num_conflicts)
    if state in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        result.update(block=[solver.value(x) for x in block],
                      permutations=[[solver.value(x) for x in p] for p in actions])
    return result


def plant(sizes):
    rng = Random(49484)
    layout = list(range(84))
    rng.shuffle(layout)
    maps = []
    for size in sizes:
        rp = rng.sample(range(21),21)
        cp = [rng.sample(range(4),4) for _ in rp]
        entries = []
        for r in range(21):
            for c in range(4):
                a,b = layout[4*r+c], layout[4*rp[r]+cp[r][c]]
                if a != 83 and b != 83:
                    entries.append((a,b))
        maps.append(rng.sample(entries,size))
    return maps


def main():
    data = ROOT/"data/corpus.json"
    prior = ROOT/"experiments/projective_eye_maps/result.json"
    coords = ROOT/"experiments/marker_policy_dependence/result.json"
    cert = ROOT/"experiments/product_action/certificate.json"
    rows = json.loads(data.read_bytes())["full"]
    assert sum(map(len,rows.values())) == 1036
    maps = {k:v["maps"] for k,v in json.loads(prior.read_bytes())["results"].items()}
    windows = json.loads(coords.read_bytes())["maximal"]
    def pairs(left,right):
        return [list(x) for x in dict(zip(left,right,strict=True)).items()]
    assert maps["registered"] == [pairs(rows[a][i:i+l],rows[b][j:j+l])
                                 for a,i,b,j,l in windows]
    for gap in (11,12):
        columns = [[rows[n][s+k+2*(n=="W1" and k>=gap)] for k in range(24)]
                   for n,s in (("E2",45),("E2",80),("W1",40),("W1",70))]
        assert maps[f"caboose{gap}"] == [pairs(columns[0],col) for col in columns[1:]]
    certificates = json.loads(cert.read_bytes())
    cases = {}
    positive = plant([len(m) for m in maps["registered"]+maps["caboose11"][1:]])
    negative = [[(i,(i+1)%83) for i in range(83)]]
    for name,control in (("positive",positive),("negative",negative)):
        b = pair_bounds(control,83)
        case = cases[name] = {"maps":control,"sizes":{"4":solve(control,b,4)}}
        print(name,case["sizes"]["4"]["status"],flush=True)
    assert cases["negative"]["sizes"]["4"]["status"] == "DEGREE_EXCLUDED"
    for gap in (11,12):
        full = maps["registered"]+maps[f"caboose{gap}"]
        assert set(map(tuple,full[4])) <= set(map(tuple,full[0]))
        for drop in (None,1,2):
            name = f"joint{gap}" + ("" if drop is None else f"_drop{drop}")
            selected = [m for i,m in enumerate(full) if i not in (4,drop)]
            bounds = pair_bounds(selected,83)
            eight = certificates[name]["clique"]
            assert all(bounds[min(a,b),max(a,b)] > 42
                       for i,a in enumerate(eight) for b in eight[i+1:])
            case = cases[name] = dict(maps=selected,sizes={})
            for width in SIZES:
                if 84//width < 8:
                    result = dict(status="CLIQUE_EXCLUDED",clique=eight)
                else:
                    result = solve(selected,bounds,width)
                case["sizes"][str(width)] = result
                print(name,width,result["status"],flush=True)
    paths = [data,prior,coords,cert,HERE/"PLAN.md",Path(__file__),
             ROOT/"experiments/product_action/run.py"]
    result = dict(cases=cases,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"result.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    main()
