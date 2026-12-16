import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from ortools.sat.python import cp_model

from run import HERE, bounds, digest


def solve(maps, width, hint=None):
    height = 84 // width
    model = cp_model.CpModel()
    fibers = [model.new_int_var(0, min(height - 1, x), f"f{x}") for x in range(83)]
    vacancy = model.new_int_var(0, height - 1, "vacancy")
    for i in range(height):
        members = []
        for label in fibers + [vacancy]:
            member = model.new_bool_var("")
            model.add(label == i).only_enforce_if(member)
            model.add(label != i).only_enforce_if(~member)
            members.append(member)
        model.add(sum(members) == width)

    for (x, y), capacity in bounds(maps, 83).items():
        if capacity > width:
            model.add(fibers[x] != fibers[y])

    for m in maps:
        perm = [model.new_int_var(0, height - 1, "") for _ in range(height)]
        model.add_all_different(perm)
        for x, y in m.items():
            model.add_element(fibers[x], perm, fibers[y])
    if hint is not None:
        names = {}
        for label, old in zip(fibers, hint):
            model.add(label == names.setdefault(old, len(names)))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 6
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = {"status": solver.status_name(status)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        f = [solver.value(label) for label in fibers]
        assert sorted(Counter(f).values()) == [width - 1] + [width] * (height - 1)
        for m in maps:
            pairs = {(f[x], f[y]) for x, y in m.items()}
            assert len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})
        result["fibers"] = f
    return result


def main():
    previous = HERE / "result.json"
    data = json.loads(previous.read_text(encoding="utf-8"))
    maps = lambda group: [{int(k): v for k, v in m.items()} for m in data[group]]
    positive = maps("positive_maps")
    planted = solve(positive, 12, [c // 12 for c in data["positive_cells"]])
    assert "fibers" in planted
    blind = solve(positive, 12)
    widths = [int(w) for w, c in data["results"]["joint"].items() if not c["excludes"]]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(zip(widths, pool.map(lambda w: solve(maps("maps"), w), widths)))
    result = dict(source_sha256=digest(previous), code_sha256=digest(HERE / "exact.py"),
                  planted=planted, blind=blind, joint=results)
    (HERE / "exact.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("blind", blind["status"], "joint", {w: r["status"] for w, r in results.items()})


if __name__ == "__main__":
    main()
