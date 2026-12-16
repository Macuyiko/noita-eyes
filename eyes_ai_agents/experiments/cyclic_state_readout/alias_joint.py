import itertools
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model

from alias import HERE, SOURCE, digest, policies, verify

MOD = 83


def fit(rows, tied, n, separation, hint=None):
    model = cp_model.CpModel()
    phase = {(p, i): model.new_int_var(0, n-1, "")
             for p, a in rows.items() for i in range(1, len(a))}
    for p in rows:
        model.add(phase[p, 1] == 0)
    origin = model.new_int_var(0, n-1, "")
    table = [[0 if (s-o) % n == separation else (s-o) % n for o in range(n)]
             for s in range(n)]
    kinds = [model.new_int_var(0, n-1, "") for _ in table]
    for kind, values in zip(kinds, table, strict=True):
        model.add_element(origin, values, kind)
    offsets = [model.new_int_var(0, 82, "") for i in range(n) if i != separation]
    model.add_all_different(offsets)
    expanded = offsets[:separation] + [offsets[0]] + offsets[separation:]
    model.add(offsets[0] == 0)
    # Offset scale and translation can be absorbed into the wheel.
    model.add(offsets[1] == 1)
    coord = [model.new_int_var(0, 82, "") for _ in range(83)]
    model.add_all_different(coord)
    model.add(coord[66] == 0)
    shift = [model.new_int_var(0, 82, "") for _ in tied]
    for group, center in zip(tied, shift, strict=True):
        delta = model.new_int_var(0, n-1, "")
        for p, i in group:
            a, b = phase[p, i-1], phase[p, i]
            w = model.new_bool_var("")
            model.add(b == a+delta-n*w)
            kind = model.new_int_var(0, n-1, "")
            model.add_element(b, kinds, kind)
            offset = model.new_int_var(0, 82, "")
            model.add_element(kind, expanded, offset)
            w = model.new_bool_var("")
            model.add(coord[rows[p][i]] == center+offset-83*w)
    if hint is not None:
        phase_key, wheel, values = hint
        model.add(origin == 0)
        for x, v in zip(coord, wheel, strict=True):
            model.add(x == v)
        for x, v in zip(offsets, values, strict=True):
            model.add(x == v)
        for (p, i), v in phase.items():
            model.add(v == phase_key[p][i])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 15
    status = solver.solve(model)
    out = dict(status=solver.status_name(status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        k = {p: [None] + [solver.value(phase[p, i]) for i in range(1, len(row))]
             for p, row in rows.items()}
        alias = [solver.value(x) for x in kinds]
        wheel = [solver.value(x) for x in coord]
        values = [solver.value(x) for x in expanded]
        centers = [solver.value(x) for x in shift]
        verify(rows, tied, n, True, k, alias)
        for group, c in zip(tied, centers, strict=True):
            for p, i in group:
                assert wheel[rows[p][i]] == (c + values[alias[k[p][i]]]) % 83
        out.update(phases=k, classes=alias, wheel=wheel, offsets=values, centers=centers)
    return out


def plant():
    rng = random.Random(60371)
    wheel = rng.sample(range(83), 83)
    wheel = [(x-wheel[66]) % 83 for x in wheel]
    inverse = {x:i for i, x in enumerate(wheel)}
    values = [0, 1, 8, 21, 37]
    offset = values[:2] + [0] + values[2:]
    paired = [(rng.randrange(6), rng.randrange(83)) for _ in range(16)]
    phases = {}
    rows = {}
    for p in ("a", "b", "c", "d"):
        phase = 0
        rows[p] = [66, 66]
        phases[p] = [None, 0]
        for step, center in [(rng.randrange(6), rng.randrange(83)) for _ in range(3)] + paired:
            phase = (phase+step) % 6
            phases[p].append(phase)
            rows[p].append(inverse[(center+offset[phase]) % 83])
    ties = tuple(tuple((p, i) for p in rows) for i in range(5, 21))
    known = fit(rows, ties, 6, 2, (phases, wheel, values))
    assert "wheel" in known
    blind = fit(rows, ties, 6, 2)
    return dict(known=known, blind=blind)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    with ThreadPoolExecutor(max_workers=4) as pool:
        control = pool.submit(plant)
        todo = []
        for name, n in (("joint_0_full_(11, 11)", 6), ("joint_0_repeat_(11, 11)", 5)):
            for d in range(1, n//2+1):
                todo.append((name, n, d, pool.submit(fit, rows, cases[name], n, d)))
        results = [dict(policy=name, tags=n, alias_gap=d, **future.result()) for name, n, d, future in todo]
        controls = control.result()
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "alias.py", HERE / "ALIAS_JOINT_PLAN.md")},
                  coordinates="zero-based header-inclusive tied destination",
                  results=results, controls=controls)
    (HERE / "alias_joint.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                            encoding="utf-8")
    print("blind", controls["blind"]["status"], "actual",
          [(x["policy"], x["alias_gap"], x["status"]) for x in results])


if __name__ == "__main__":
    main()
