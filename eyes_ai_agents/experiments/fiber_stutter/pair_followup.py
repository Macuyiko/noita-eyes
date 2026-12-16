import itertools
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from ortools.sat.python import cp_model

from forecast import HERE, SOURCE, sha
from pairs import INDEX, PAIRS, replay
from run import bounds


def solve(maps, geometry, supplied=None):
    model = cp_model.CpModel()
    cells = [model.new_int_var(0, 27, "") for _ in range(83)]
    vacancy = model.new_int_var(0, 27, "")
    if supplied is not None:
        for c, value in zip(cells, supplied, strict=True):
            model.add(c == value)
    for i in range(28):
        members = []
        for cell in cells + [vacancy]:
            is_member = model.new_bool_var("")
            model.add(cell == i).only_enforce_if(is_member)
            model.add(cell != i).only_enforce_if(~is_member)
            members.append(is_member)
        model.add(sum(members) == 3)
    for (x, y), size in bounds(maps, 83).items():
        if size > 3:
            model.add(cells[x] != cells[y])

    swap = [1, 0, 2, 3, 4, 5, 6, 7]
    induced = [INDEX[tuple(sorted(swap[v] for v in pair))] for pair in PAIRS]
    actions = []
    vertices = []
    for i, m in enumerate(maps):
        if i == 3:
            action = induced
            vertices.append(swap)
        elif geometry:
            vertex_map = [model.new_int_var(0, 7, "") for _ in range(8)]
            vertices.append(vertex_map)
            model.add_all_different(vertex_map)
            action = []
            for u, v in PAIRS:
                a, b = model.new_int_var(0, 7, ""), model.new_int_var(0, 7, "")
                model.add_min_equality(a, [vertex_map[u], vertex_map[v]])
                model.add_max_equality(b, [vertex_map[u], vertex_map[v]])
                edge = model.new_int_var(0, 27, "")
                model.add_allowed_assignments([a, b, edge], [(s, t, j) for j, (s, t) in enumerate(PAIRS)])
                action.append(edge)
        else:
            action = [model.new_int_var(0, 27, "") for _ in PAIRS]
            model.add_all_different(action)
        actions.append(action)
        for x, y in m.items():
            model.add_element(cells[x], action, cells[y])

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        groups = [solver.value(c) for c in cells]
        moves = [[solver.value(a) for a in p] for p in actions]
        assert Counter(Counter(groups).values()) == {2: 1, 3: 27}
        for p, m in zip(moves, maps, strict=True):
            assert sorted(p) == list(range(28))
            assert all(groups[y] == p[groups[x]] for x, y in m.items())
        assert sum(x == y for x, y in enumerate(moves[-1])) == 16
        assert all(moves[-1][moves[-1][x]] == x for x in range(28))
        result.update(groups=groups, quotient_moves=moves)
        if geometry:
            result["moves"] = [[solver.value(v) for v in p] for p in vertices]
            replay(maps, result, True)
    return result


def main():
    previous = HERE / "pairs_initial.json"
    initial = json.loads(previous.read_bytes())
    assert sha(SOURCE) == initial["hashes"]["corpus.json"]
    maps, plant = ([{int(x): y for x, y in m.items()} for m in initial[k]]
                   for k in ("maps", "plant"))
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    for m, (a, i, b, j, length) in zip(maps, initial["windows"], strict=True):
        assert list(m.items()) == list(dict(zip(rows[a][i:i+length], rows[b][j:j+length])).items())
    jobs = dict(cycle_known=(plant, False, initial["plant_groups"]),
                cycle_blind=(plant, False), cycle_target=(maps, False),
                geometry_blind=(plant, True), geometry_target=(maps, True))
    with ThreadPoolExecutor(max_workers=5) as pool:
        pending = {name: pool.submit(solve, *args) for name, args in jobs.items()}
        results = {name: future.result() for name, future in pending.items()}
    assert "groups" in results["cycle_known"]
    receipt = dict(hashes={p.name: sha(p) for p in (previous, SOURCE, HERE / "pair_followup.py",
                                                   HERE / "PAIRS_PLAN.md")},
                   results=results)
    (HERE / "pair_followup.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print({name: r["status"] for name, r in results.items()})


if __name__ == "__main__":
    main()
