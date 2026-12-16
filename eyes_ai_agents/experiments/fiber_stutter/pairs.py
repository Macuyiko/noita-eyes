import itertools
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from ortools.sat.python import cp_model

from forecast import SOURCE, sha
from run import HERE, WINDOWS, bounds

PAIRS = list(itertools.combinations(range(8), 2))
INDEX = {p: i for i, p in enumerate(PAIRS)}


def solve(maps, swap_only, supplied=None):
    model = cp_model.CpModel()
    cells = [model.new_int_var(0, 27, "") for _ in range(83)]
    vacancy = model.new_int_var(0, 27, "")
    # Vertex renaming can send the first observed pair to (0, 1).
    if supplied is None:
        model.add(cells[0] == 0)
    else:
        for g, p in zip(cells, supplied, strict=True):
            model.add(g == p)
    for i in range(28):
        members = []
        for cell in cells + [vacancy]:
            member = model.new_bool_var("")
            model.add(cell == i).only_enforce_if(member)
            model.add(cell != i).only_enforce_if(~member)
            members.append(member)
        model.add(sum(members) == 3)
    for (x, y), size in bounds(maps, 83).items():
        if size > 3:
            model.add(cells[x] != cells[y])

    actions = []
    for i, m in enumerate(maps):
        vertices = [model.new_int_var(0, 7, "") for _ in range(8)]
        actions.append(vertices)
        model.add_all_different(vertices)
        if swap_only and i == len(maps) - 1:
            fixed = []
            for v, image in enumerate(vertices):
                f = model.new_bool_var("")
                model.add(image == v).only_enforce_if(f)
                model.add(image != v).only_enforce_if(~f)
                fixed.append(f)
            model.add(sum(fixed) == 6)
        edge_action = []
        choices = [(u, v, INDEX[tuple(sorted((u, v)))])
                   for u in range(8) for v in range(8) if u != v]
        for u, v in PAIRS:
            edge = model.new_int_var(0, 27, "")
            model.add_allowed_assignments([vertices[u], vertices[v], edge], choices)
            edge_action.append(edge)
        for x, y in m.items():
            model.add_element(cells[x], edge_action, cells[y])

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 12
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result.update(groups=[solver.value(g) for g in cells],
                      moves=[[solver.value(v) for v in p] for p in actions])
        replay(maps, result, swap_only)
    return result


def replay(maps, result, swap_only):
    groups = result["groups"]
    moves = result["moves"]
    assert Counter(Counter(groups).values()) == {2: 1, 3: 27}
    for m, p in zip(maps, moves, strict=True):
        assert set(p) == set(range(8))
        for x, y in m.items():
            assert {p[v] for v in PAIRS[groups[x]]} == set(PAIRS[groups[y]])
    if swap_only:
        assert sum(i != v for i, v in enumerate(moves[-1])) == 2


def plant(sizes):
    rng = random.Random(580)
    cells = rng.sample(range(84), 83)
    inverse = {c: x for x, c in enumerate(cells)}
    maps = []
    for i, size in enumerate(sizes):
        p = rng.sample(range(8), 8) if i < 3 else [1, 0, 2, 3, 4, 5, 6, 7]
        local = [rng.sample(range(3), 3) for _ in PAIRS]
        action = [3 * INDEX[tuple(sorted(p[v] for v in PAIRS[c // 3]))] +
                  local[c // 3][c % 3] for c in cells]
        edges = [(x, inverse[c]) for x, c in enumerate(action) if c in inverse]
        if i == 3:
            fixed = [(x, y) for x, y in edges if x == y]
            other = [(x, y) for x, y in edges if x != y]
            chosen = rng.sample(fixed, 10) + rng.sample(other, size - 10)
        else:
            chosen = rng.sample(edges, size)
        maps.append(dict(chosen))
    return maps, [c // 3 for c in cells]


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = []
    for a, i, b, j, width in WINDOWS:
        edges = list(zip(rows[a][i:i+width], rows[b][j:j+width], strict=True))
        m = dict(edges)
        assert len(edges) == width and len(set(m.values())) == len(m)
        assert all(m[x] == y for x, y in edges)
        maps.append(m)
    positive, groups = plant(list(map(len, maps)))
    jobs = {
        "known": (positive, True, groups),
        "blind": (positive, True),
        "swap": (maps, True),
        "any": (maps, False),
    }
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending = {name: pool.submit(solve, *args) for name, args in jobs.items()}
        results = {name: job.result() for name, job in pending.items()}
    assert "groups" in results["known"]
    record = dict(hashes={p.name: sha(p) for p in (SOURCE, Path(__file__), HERE / "run.py",
                                                   HERE / "PAIRS_PLAN.md")},
                  coordinates="zero-based header-inclusive, starts plus length",
                  windows=WINDOWS, maps=maps, plant=positive, plant_groups=groups, results=results)
    (HERE / "pairs.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print({name: r["status"] for name, r in results.items()})


if __name__ == "__main__":
    from pathlib import Path

    main()
