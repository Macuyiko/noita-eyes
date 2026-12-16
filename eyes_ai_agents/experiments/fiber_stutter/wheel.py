import itertools
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model

from forecast import SOURCE, sha
from run import HERE, WINDOWS


def solve(maps, reflect, supplied=None):
    model = cp_model.CpModel()
    groups = [model.new_int_var(0, 27, f"g{i}") for i in range(83)]
    vacancy = model.new_int_var(0, 27, "vacancy")
    model.add(groups[0] == 0)
    if supplied is not None:
        for g, p in zip(groups, supplied, strict=True):
            model.add(g == (p - supplied[0]) % 28)
    for i in range(28):
        members = []
        for g in groups + [vacancy]:
            member = model.new_bool_var("")
            model.add(g == i).only_enforce_if(member)
            model.add(g != i).only_enforce_if(~member)
            members.append(member)
        model.add(sum(members) == 3)

    actions = []
    for m in maps:
        shift = model.new_int_var(0, 27, "")
        neg = model.new_bool_var("") if reflect else None
        actions.append((shift, neg))
        for x, y in m.items():
            wrap = model.new_bool_var("")
            same = model.add(groups[y] == groups[x] + shift - 28 * wrap)
            if neg is not None:
                same.only_enforce_if(~neg)
                model.add(groups[y] + groups[x] == shift + 28 * wrap).only_enforce_if(neg)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 12
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        values = [solver.value(g) for g in groups]
        moves = [(-1 if n is not None and solver.value(n) else 1, solver.value(s))
                 for s, n in actions]
        assert Counter(Counter(values).values()) == {2: 1, 3: 27}
        assert all(values[y] == (sign * values[x] + step) % 28
                   for m, (sign, step) in zip(maps, moves, strict=True) for x, y in m.items())
        result.update(groups=values, moves=moves)
    return result


def translation_certificate(maps):
    stutter = maps[-1]
    anchor = next(x for x, y in stutter.items() if x == y)
    groups = [{i} for i in range(83)]
    operations = [op for m in maps for op in (m, {y: x for x, y in m.items()})]

    def merge(values):
        touched = [g for g in groups if g & values]
        if len(touched) < 2:
            return False
        groups[:] = [g for g in groups if g not in touched]
        groups.append(set.union(*touched))
        return True

    for x, y in stutter.items():
        merge({x, y})
    changed = True
    while changed:
        changed = False
        for m in operations:
            for g in groups[:]:
                changed |= merge({m[x] for x in g if x in m})
    return dict(fixed_label=anchor, largest_group=sorted(max(groups, key=len)),
                forced_groups=[sorted(g) for g in groups if len(g) > 1])


def planted(sizes, reflect):
    rng = random.Random(579 + reflect)
    cells = rng.sample(range(84), 83)
    inverse = {cell: x for x, cell in enumerate(cells)}
    maps = []
    for i, size in enumerate(sizes):
        sign = -1 if reflect and i % 2 == 0 else 1
        step = rng.randrange(28) if i < 3 else 0
        local = [rng.sample(range(3), 3) for _ in range(28)]
        action = [3 * ((sign * (c // 3) + step) % 28) + local[c // 3][c % 3] for c in cells]
        edges = [(x, inverse[c]) for x, c in enumerate(action) if c in inverse]
        maps.append(dict(rng.sample(edges, size)))
    return maps, [c // 3 for c in cells]


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = []
    for a, i, b, j, width in WINDOWS:
        edges = list(zip(rows[a][i:i+width], rows[b][j:j+width], strict=True))
        assert len(edges) == width
        m = dict(edges)
        assert len(m) == len(set(m.values())) and all(m[x] == y for x, y in edges)
        maps.append(m)

    cases = {}
    for reflect in (False, True):
        p, positions = planted(list(map(len, maps)), reflect)
        cases[reflect] = [(p, reflect, positions), (p, reflect), (maps[:3], reflect), (maps, reflect)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [(f"{family}_{kind}", pool.submit(solve, *args))
                for family, seq in cases.items()
                for kind, args in zip(("known", "blind", "long", "joint"), seq, strict=True)]
        results = {name: future.result() for name, future in jobs}
    assert all("groups" in results[f"{family}_known"] for family in cases)
    result = dict(hashes={p.name: sha(p) for p in
                          (SOURCE, Path(__file__), HERE / "run.py", HERE / "WHEEL_PLAN.md")},
                  coordinates="zero-based header-inclusive, starts plus length",
                  windows=WINDOWS, maps=maps, translation=translation_certificate(maps), results=results)
    (HERE / "wheel.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result["translation"])
    print({name: r["status"] for name, r in results.items()})


if __name__ == "__main__":
    main()

