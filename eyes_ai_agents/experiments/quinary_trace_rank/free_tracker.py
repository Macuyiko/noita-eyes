import itertools
import json
from pathlib import Path

import numpy as np
from ortools.sat.python import cp_model

from run import CHARTS, HERE, SOURCE, digest
from selected import policies
from tracker import check_classes, encode, shapes, trajectory


def solve(rows, ties, chart, factor):
    positions, index, visible = shapes(rows, chart)
    terms = trajectory(rows, index, visible, factor)
    panel_id = {p: i for i, p in enumerate(rows)}
    reset = np.zeros((len(positions), len(panel_id)), dtype=np.int32)
    for j, (p, i) in enumerate(positions):
        if i >= 1:
            reset[j, panel_id[p]] = pow(factor, i-1, 5)
    support = np.column_stack((terms, reset))
    relations = encode(rows, index, visible, ties)
    model = cp_model.CpModel()
    variables = [model.new_int_var(0, 4, "") for _ in range(support.shape[1])]
    known = {}
    def is_zero(form):
        key = tuple(map(int, form % 5))
        if not any(key):
            return 1
        if key not in known:
            total = model.new_int_var(0, 4*sum(key), "")
            model.add(total == sum(c*x for c, x in zip(key, variables) if c))
            remainder = model.new_int_var(0, 4, "")
            model.add_modulo_equality(remainder, total, 5)
            b = model.new_bool_var("")
            model.add(remainder == 0).only_enforce_if(b)
            model.add(remainder != 0).only_enforce_if(~b)
            known[key] = b
        return known[key]
    for src, dst, c, a, b in relations:
        u = is_zero(c @ support[src]) if a else 0
        v = is_zero(c @ support[dst]) if b else 0
        model.add(u == v)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 6
    status = solver.solve(model)
    out = dict(status=solver.status_name(status), forms=len(known))
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        key = [solver.value(v) for v in variables]
        h = support @ key % 5
        for p, row in rows.items():
            previous = key[4 + panel_id[p]]
            assert previous == h[index[p, 1]]
            for i in range(2, len(row)):
                prior = visible[index[p, i-1]]
                previous = (factor*previous + sum(int(d)*k for d, k in zip(prior, key[:3])) + key[3]) % 5
                assert previous == h[index[p, i]]
        out.update(key=key, **check_classes(rows, positions, index, visible, h, ties))
    return out


def plant():
    rows = {}
    for p, old in enumerate((0, 1, 4)):
        x, y, z, h = 1, 0, 3, old
        rows[str(p)] = [28, 28]
        for i in range(2, 25):
            code = (i % 4)+1
            x, y, z, h = ((x+code) % 5, (y+h) % 5, (z+code*x) % 5, (3*h+z+1) % 5)
            rows[str(p)].append(25*x+5*y+z)
    ties = tuple(tuple((p, i) for p in rows) for i in range(2, 25))
    positive = solve(rows, ties, CHARTS[0], 3)
    assert "key" in positive and not positive["failures"]
    return positive


def main():
    known = plant()
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    outcomes = []
    for trim, chart, a in itertools.product(range(2), CHARTS, range(5)):
        policy = f"joint_{trim}_repeat_(11, 11)"
        outcomes.append(dict(policy=policy, chart=chart, factor=a,
                             **solve(rows, cases[policy], chart, a)))
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "tracker.py", HERE / "FREE_TRACKER_PLAN.md")},
                  coordinates="zero-based header-inclusive, raw1 free resets",
                  outcomes=outcomes, plant=known)
    (HERE / "free_tracker.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8")
    print({s: sum(x["status"] == s for x in outcomes)
           for s in ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN")})
    print([(x["policy"], x["chart"], x["factor"], x.get("failures")) for x in outcomes if "key" in x])


if __name__ == "__main__":
    main()
