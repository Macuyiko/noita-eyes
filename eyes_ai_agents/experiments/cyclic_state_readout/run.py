import itertools
import json
import random
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, digest
from selected import policies

MOD = 83


def degree(sets):
    neighbors = defaultdict(set)
    for s in sets:
        for x in s:
            neighbors[x].update(set(s)-{x})
    x = max(neighbors, key=lambda p: (len(neighbors[p]), -p))
    return x, sorted(neighbors[x])


def embedding(sets, count, progression, known=None):
    if max(map(len, sets)) > count:
        return dict(status="SIZE_EXCLUDED")
    node, adj = degree(sets)
    cap = 2*(count-1) if progression else count*(count-1)
    if len(adj) > cap:
        for y in adj:
            assert any(node in s and y in s for s in sets)
        return dict(status="DEGREE_EXCLUDED", node=node, neighbors=adj, cap=cap)
    model = cp_model.CpModel()
    labels = sorted(set().union(*map(set, sets)))
    value = {x: model.new_int_var(0, MOD-1, f"q{x}") for x in labels}
    model.add_all_different(value.values())
    anchor = max(range(len(sets)), key=lambda i: (len(sets[i]), tuple(sets[i])))
    shift = [model.new_int_var(0, MOD-1, "") for s in sets]
    if progression:
        offsets = list(range(count))
    else:
        offsets = [model.new_int_var(0, MOD-1, "") for _ in range(count)]
        model.add_all_different(offsets)
        if known is None:
            model.add(offsets[0] == 0)
            model.add(offsets[1] == 1)
    if known is None:
        model.add(shift[anchor] == 0)
    else:
        for x, var in value.items():
            model.add(var == known[0][x])
        if not progression:
            for var, k in zip(offsets, known[1], strict=True):
                model.add(var == k)
    for i, s in enumerate(sets):
        selectors = [model.new_int_var(0, count-1, "") for _ in s]
        for j, (x, state) in enumerate(zip(s, selectors, strict=True)):
            d = model.new_int_var(0, MOD-1, "")
            model.add_element(state, offsets, d)
            wrap = model.new_bool_var("")
            model.add(value[x] == shift[i] + d - MOD*wrap)
            if i == anchor and not progression and known is None:
                model.add(state == j)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 12
    status = solver.solve(model)
    out = dict(status=solver.status_name(status), labels=len(labels))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        q = {x: solver.value(var) for x, var in value.items()}
        step = [solver.value(x) for x in offsets]
        starts = [solver.value(x) for x in shift]
        assert len(set(q.values())) == len(q) and len(set(step)) == count
        assert all({(q[x] - s) % MOD for x in g} <= set(step)
                   for g, s in zip(sets, starts, strict=True))
        out.update(key=q, offsets=step, shifts=starts)
    return out


def plant(count, prog):
    rng = random.Random(601 + count + 10*prog)
    key = rng.sample(range(MOD), MOD)
    inverse = {v:k for k, v in enumerate(key)}
    steps = list(range(count)) if prog else [0, 1]+rng.sample(range(2, MOD), count-2)
    sets = []
    for i in range(24):
        start = rng.randrange(MOD)
        g = rng.sample(steps, count if i < 8 else 3)
        sets.append(tuple(sorted(inverse[(start+d) % MOD] for d in g)))
    a = embedding(sets, count, prog, (key, steps))
    assert "key" in a
    b = embedding(sets, count, prog)
    return dict(sets=sets, known=a, blind=b)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert embedding([(0, i) for i in range(1, 14)], 4, False)["status"] == "DEGREE_EXCLUDED"
    unique = {}
    for name, ties in policies().items():
        if name.startswith("long_") or (name.startswith("joint_") and "(11, 11)" in name):
            sets = {tuple(sorted({rows[p][i] for p, i in g})) for g in ties}
            signature = tuple(sorted(s for s in sets if len(s) > 1))
            unique.setdefault(signature, []).append(name)
    inputs = [(s, names, k, p) for s, names in unique.items()
              for k, p in [(4, False), (5, False), *((j, True) for j in range(4, 9))]]
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [(names, s, k, p, pool.submit(embedding, s, k, p)) for s, names, k, p in inputs]
        plants = [(k, p, pool.submit(plant, k, p))
                  for k, p in itertools.product((4, 5), (False, True))]
        results = []
        for names, s, k, p, job in jobs:
            outcome = job.result()
            results.append(dict(policies=names, sets=s, count=k, progression=p, **outcome))
            print(names, k, p, outcome["status"], flush=True)
        controls = [dict(count=k, progression=p, **future.result()) for k, p, future in plants]
    receipt = dict(hashes={str(p.relative_to(ROOT)): digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "PLAN.md",
                           HERE.parent / "quinary_trace_rank" / "selected.py")},
                  coordinates="zero-based header-inclusive output positions",
                  results=results, controls=controls)
    (HERE / "result.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                      encoding="utf-8")
    print("controls", [(p["count"], p["progression"], p["blind"]["status"]) for p in controls])


if __name__ == "__main__":
    main()
