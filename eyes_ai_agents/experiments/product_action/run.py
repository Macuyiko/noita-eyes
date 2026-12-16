"""Balanced product actions for observed partial eye permutations."""
import hashlib
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GRIDS = ((2,42), (3,28), (4,21), (6,14), (7,12))


def pair_bounds(maps, n):
    operations = [op for edges in maps
                  for op in (edges, [(b,a) for a,b in edges])]
    output = {}
    for x in range(n):
        for y in range(x):
            parent = list(range(n))
            size = [1]*n

            def root(a):
                while parent[a] != a:
                    a = parent[a]
                return a

            def merge(a, b):
                a, b = root(a), root(b)
                if a == b:
                    return False
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                return True

            merge(x,y)
            while True:
                changed = False
                for op in operations:
                    representative = {}
                    for a,b in op:
                        k = root(a)
                        if k in representative:
                            changed |= merge(b, representative[k])
                        else:
                            representative[k] = b
                if not changed:
                    break
            output[y,x] = max(size)
    return output


def solve(maps, n, h, w, bounds):
    model = cp_model.CpModel()
    def vector(name, size, limit):
        return [model.new_int_var(0, limit-1, f"{name}_{i}") for i in range(size)]

    rows, cols = vector("r", n, h), vector("c", n, w)
    cells = vector("p", n, h*w)
    for p,r,c in zip(cells, rows, cols):
        model.add(p == w*r+c)
    model.add_all_different(cells)
    model.add(cells[0] == 0)
    for (a,b), minimum in bounds.items():
        if minimum > w:
            model.add(rows[a] != rows[b])
        if minimum > h:
            model.add(cols[a] != cols[b])
    generators = []
    for j, edges in enumerate(maps):
        rp, cp = vector(f"R{j}", h, h), vector(f"C{j}", w, w)
        model.add_all_different(rp)
        model.add_all_different(cp)
        generators.append((rp, cp))
        for a,b in edges:
            model.add_element(rows[a], rp, rows[b])
            model.add_element(cols[a], cp, cols[b])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 12
    status = solver.solve(model)
    result = dict(status=solver.status_name(status), seconds=solver.wall_time,
                  conflicts=solver.num_conflicts,
                  forbidden_pairs=[sum(v>w for v in bounds.values()),
                                   sum(v>h for v in bounds.values())])
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result.update(cells=[solver.value(x) for x in cells],
                      generators=[[[solver.value(x) for x in op] for op in g]
                                  for g in generators])
        replay(maps, h, w, result)
    return result


def replay(maps, h, w, result):
    cells = result["cells"]
    assert len(set(cells)) == len(cells)
    assert all(0 <= x < h*w for x in cells)
    for (rp,cp), edges in zip(result["generators"], maps, strict=True):
        assert sorted(rp) == list(range(h)) and sorted(cp) == list(range(w))
        for a,b in edges:
            r,c = divmod(cells[a],w)
            assert w*rp[r]+cp[c] == cells[b]


def planted(sizes):
    rng = Random(8437)
    cells = list(range(84))
    rng.shuffle(cells)
    inverse = {c:i for i,c in enumerate(cells[:83])}
    maps = []
    for size in sizes:
        rp, cp = list(range(7)), list(range(12))
        rng.shuffle(rp)
        rng.shuffle(cp)
        candidates = []
        for a,x in enumerate(cells[:83]):
            r,c = divmod(x,12)
            y = 12*rp[r]+cp[c]
            if y in inverse:
                candidates.append((a,inverse[y]))
        maps.append(rng.sample(candidates,size))
    return maps


def main():
    source = ROOT/"data/corpus.json"
    relations = ROOT/"experiments/projective_eye_maps/result.json"
    coordinates = ROOT/"experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values())) == 1036
    maps = {k:v["maps"] for k,v in json.loads(relations.read_bytes())["results"].items()}
    windows = json.loads(coordinates.read_bytes())["maximal"]
    registered = [list(dict(zip(rows[a][i:i+l],rows[b][j:j+l])).items())
                  for a,i,b,j,l in windows]
    copies = (("E2",45),("E2",80),("W1",40),("W1",70))
    for gap in (11,12):
        blocks = [[rows[n][s+k+2*(n=="W1" and k>=gap)] for k in range(24)]
                  for n,s in copies]
        actual = [list(dict(zip(blocks[0], b)).items()) for b in blocks[1:]]
        assert json.loads(json.dumps(actual)) == maps[f"caboose{gap}"]
    assert json.loads(json.dumps(registered)) == maps["registered"]
    results = {}

    def check(name, edges, n, grids):
        bounds = pair_bounds(edges,n)
        results[name] = {}
        for h,w in grids:
            result = solve(edges,n,h,w,bounds)
            results[name][f"{h}x{w}"] = result
            print(name,h,w,result["status"],round(result["seconds"],2),
                  result["forbidden_pairs"],flush=True)
        return results[name]

    negative = [[(0,1),(1,2),(2,0)]]
    assert check("negative",negative,4,[(2,2)])["2x2"]["status"] == "INFEASIBLE"
    positive = planted([len(e) for e in maps["registered"]+maps["caboose11"]])
    # This check is recovery of a compatible embedding with hidden coordinates.
    check("positive",positive,83,[(7,12)])
    for gap in (11,12):
        check(f"joint{gap}",maps["registered"]+maps[f"caboose{gap}"],83,GRIDS)
    excluded = [grid for grid in GRIDS if any(
        results[f"joint{gap}"][f"{grid[0]}x{grid[1]}"]["status"] == "INFEASIBLE"
        for gap in (11,12))]
    check("registered",maps["registered"],83,excluded)
    paths = [source,relations,coordinates,HERE/"PLAN.md",Path(__file__)]
    payload = dict(results=results, positive=positive, negative=negative,
                   hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__ == "__main__":
    main()
