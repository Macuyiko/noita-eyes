import itertools
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, digest
from selected import policies


def stutter(rows):
    a, b = rows["E1"][33:50], rows["W1"][33:50]
    equal = [33+i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x == y]
    different = [33+i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    assert equal == list(range(37, 50)) and different == list(range(33, 37))
    return dict(equal=equal, different=different)


def fit(rows, tied, n, gap, arrival, supplied=None):
    model = cp_model.CpModel()
    phase = {(p, i): model.new_int_var(0, n-1, "")
             for p, a in rows.items() for i in range(1, len(a))}
    # The alias pair is (origin, origin+gap). Keep its rotation
    # free, since the shared reset fixes the global phase gauge.
    origin = model.new_int_var(0, n-1, "")
    alias = [model.new_int_var(0, n-1, "") for _ in range(n)]
    alias_table = [[0 if (tag-o) % n == gap else (tag-o) % n for o in range(n)]
                   for tag in range(n)]
    for tag in range(n):
        model.add_element(origin, alias_table[tag], alias[tag])
    for p in rows:
        model.add(phase[p, 1] == 0)
    if supplied is not None:
        for p, i in phase:
            model.add(phase[p, i] == supplied[p][i])
        model.add(origin == 0)
    for group in tied:
        step = model.new_int_var(0, n-1, "")
        states = []
        for p, i in group:
            a, b = phase[p, i-1], phase[p, i]
            wrap = model.new_bool_var("")
            model.add(b == a + step - n*wrap)
            label = model.new_int_var(0, n-1, "")
            model.add_element(b if arrival else a, alias, label)
            states.append(label)
        for a, b in itertools.combinations(range(len(group)), 2):
            p, i = group[a]
            q, j = group[b]
            if rows[p][i] == rows[q][j]:
                model.add(states[a] == states[b])
            else:
                model.add(states[a] != states[b])
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 6
    status = solver.solve(model)
    out = dict(status=solver.status_name(status))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        key = {p: [None] + [solver.value(phase[p, i]) for i in range(1, len(row))]
               for p, row in rows.items()}
        o = solver.value(origin)
        offset = [row[o] for row in alias_table]
        verify(rows, tied, n, arrival, key, offset)
        out.update(key=key, offset_classes=offset, origin=o)
    return out


def verify(rows, tied, n, arrival, key, offset):
    assert len(set(offset)) == n-1 and {v[1] for v in key.values()} == {0}
    for group in tied:
        assert len({(key[p][i] - key[p][i-1]) % n for p, i in group}) == 1
        eyes = [rows[p][i] for p, i in group]
        tags = [offset[key[p][i if arrival else i-1]] for p, i in group]
        assert all((eyes[a] == eyes[b]) == (tags[a] == tags[b])
                   for a, b in itertools.combinations(range(len(group)), 2))


def plant(arrival):
    rng = random.Random(60300 + arrival)
    rows = {}
    phases = {}
    n, gap = 6, 2
    offset = [0, 3, 0, 11, 20, 31]
    common = [(rng.randrange(n), rng.randrange(83)) for _ in range(30)]
    for p in ("A", "B", "C", "D"):
        phase = 0
        rows[p] = [66, 66]
        phases[p] = [None, 0]
        local = [(rng.randrange(n), rng.randrange(83)) for _ in range(4)]
        for u, x in local + common:
            nxt = (phase + u) % n
            rows[p].append((x + offset[nxt if arrival else phase]) % 83)
            phases[p].append(nxt)
            phase = nxt
    tied = tuple(tuple((p, i) for p in rows) for i in range(6, 36))
    verify(rows, tied, n, arrival, phases, offset)
    known = fit(rows, tied, n, gap, arrival, phases)
    blind = fit(rows, tied, n, gap, arrival)
    assert "key" in known and "key" in blind
    return dict(known=known, blind=blind)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    controls = {str(a): plant(a) for a in (False, True)}
    proof = stutter(rows)
    cases = policies()
    todo = []
    for name, ties in cases.items():
        if not name.startswith("joint_") or ("_repeat_" in name and "(11, 11)" not in name):
            continue
        n = 5 if "_repeat_" in name else 6
        todo.extend((name, n, gap, a, ties)
                    for gap, a in itertools.product(range(1, n//2+1), (False, True)))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [(name, n, gap, a, pool.submit(fit, rows, ties, n, gap, a))
                for name, n, gap, a, ties in todo]
        result = [dict(policy=name, tags=n, alias_gap=gap, arrival=a, **job.result())
                  for name, n, gap, a, job in jobs]
    for x in result:
        print(x["policy"], x["alias_gap"], x["arrival"], x["status"])
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "ALIAS_PLAN.md",
                           HERE.parent / "quinary_trace_rank" / "selected.py")},
                  coordinates="zero-based header-inclusive body destinations",
                  stutter=proof, results=result, controls=controls)
    (HERE / "alias.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()
