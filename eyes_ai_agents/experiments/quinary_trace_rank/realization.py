import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model

from run import CHARTS, HERE, SOURCE, digest, reduce
from selected import policies


def digits(x):
    return (x//25, x//5 % 5, x % 5)


def groups(rows):
    return [(p, i) for p, row in rows.items() for i in range(1, len(row))]


def prior(x):
    return x[0], x[1]-1


def coeffs(size):
    for start in range(size-1):
        for v in itertools.product(range(5), repeat=size-start-2):
            yield (0,)*start + (1,) + v + ((-1-sum(v)) % 5,)


def sumzero(positions, coeff, visible):
    return all(sum(c*visible[x][j] for c, x in zip(coeff, positions)) % 5 == 0
               for j in range(3))


def fit(rows, tied, reset, chart=CHARTS[0], decode=True):
    visible = {(p, i): tuple(chart[d] for d in digits(x)) for p, row in rows.items() for i, x in enumerate(row)}
    model = cp_model.CpModel()
    bits = {x: model.new_int_var(0, 4, "") for x in visible}
    dependencies = 0

    def zero(xs, cs):
        total = model.new_int_var(0, 4*sum(cs), "")
        model.add(total == sum(c*bits[x] for c, x in zip(cs, xs)))
        residue = model.new_int_var(0, 4, "")
        model.add_modulo_equality(residue, total, 5)
        b = model.new_bool_var("")
        model.add(residue == 0).only_enforce_if(b)
        model.add(residue != 0).only_enforce_if(~b)
        return b

    for tied_class in tied:
        a = list(map(prior, tied_class))
        for cs in coeffs(len(tied_class)):
            before, after = sumzero(a, cs, visible), sumzero(tied_class, cs, visible)
            if before and after:
                model.add(zero(a, cs) == zero(tied_class, cs))
            elif before:
                model.add(zero(a, cs) == 0)
            elif after:
                model.add(zero(tied_class, cs) == 0)
            dependencies += before or after
    by_edge = defaultdict(list)
    if decode:
        for x in groups(rows):
            by_edge[visible[prior(x)], visible[x]].append(x)
    for edges in by_edge.values():
        for a, b in itertools.combinations(edges, 2):
            match = model.new_bool_var("")
            model.add(bits[prior(a)] == bits[prior(b)]).only_enforce_if(match)
            model.add(bits[prior(a)] != bits[prior(b)]).only_enforce_if(~match)
            model.add(bits[a] == bits[b]).only_enforce_if(match)
    if reset:
        assert len({row[1] for row in rows.values()}) == 1
        for p in rows:
            model.add(bits[p, 1] == 0)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = 6
    status = solver.solve(model)
    result = dict(status=solver.status_name(status), dependencies=dependencies)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        states = {x: (*v, solver.value(bits[x])) for x, v in visible.items()}
        n = verify(rows, tied, states, reset, decode)
        result.update(hidden={p: [states[p, i][-1] for i in range(len(row))]
                              for p, row in rows.items()}, occupied=n)
    return result


def verify(rows, ties, states, reset, decode=True):
    seen = {}
    if decode:
        for x in groups(rows):
            y = prior(x)
            assert seen.setdefault((states[y], rows[x[0]][x[1]]), states[x]) == states[x]
    for group in ties:
        n = len(group)
        left = [list(v) for v in zip(*(states[prior(x)] for x in group))]
        right = [list(v) for v in zip(*(states[x] for x in group))]
        a, b, ab = [len(reduce([[1]*n]+m, n)[0]) for m in (left, right, left+right)]
        assert a == b == ab
    if reset:
        assert len({states[p, 1] for p in rows}) == 1
    return len(set(states.values()))


def plant():
    rng = random.Random(59702)
    names = [str(x) for x in range(6)]
    latent = {p: tuple(rng.randrange(5) for _ in range(4)) for p in names}
    rows = {p: [] for p in names}
    true = {}
    for i in range(14):
        for p in names:
            z = latent[p]
            true[p, i] = z
            rows[p].append(25*z[0]+5*z[1]+z[2])
            a, b, c, h = z
            move = i % 4 + 1
            latent[p] = ((a+move) % 5, (b+h) % 5, c, (h+move*c) % 5)
    ties = tuple(tuple((p, i) for p in names) for i in range(1, 14))
    # For a fixed input, the synthetic plant is invertible. If two paths
    # have the same state and visible next value under different inputs,
    # their next hidden coordinate must agree for the decoding gate.
    bins = defaultdict(set)
    for p, i in groups(rows):
        bins[true[p, i-1], rows[p][i]].add(true[p, i][-1])
    assert all(len(s) == 1 for s in bins.values())
    verify(rows, ties, true, False)
    result = fit(rows, ties, False)
    assert "hidden" in result
    return result


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    positive = plant()
    cases = policies()
    results = {}
    for t in range(2):
        for name in (f"long_{t}", f"joint_{t}_repeat_(11, 11)", f"joint_{t}_full_(11, 11)"):
            for reset in (False, True):
                r = fit(rows, cases[name], reset)
                results[str((name, reset))] = r
                print(name, reset, r["status"], r.get("occupied"), flush=True)
    relaxed = []
    for trim, chart in itertools.product(range(2), CHARTS):
        name = f"joint_{trim}_repeat_(11, 11)"
        r = fit(rows, cases[name], False, chart, False)
        relaxed.append(dict(policy=name, chart=chart, **r))
    print([(x["policy"], x["chart"], x["status"]) for x in relaxed])
    charts = []
    for case in relaxed:
        if "hidden" not in case:
            continue
        trim = int(case["policy"].split("_")[1])
        names = [case["policy"]] + [name for name in cases if name.startswith(f"joint_{trim}_full_")]
        for name, reset in itertools.product(names, (False, True)):
            r = fit(rows, cases[name], reset, case["chart"])
            charts.append(dict(policy=name, reset=reset, chart=case["chart"], **r))
    print("noncanonical", [(x["policy"], x["reset"], x["chart"], x["status"]) for x in charts])
    receipt = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, Path(__file__), HERE / "selected.py", HERE / "REALIZATION_PLAN.md")},
                  coordinates="zero-based header-inclusive destination",
                  controls=positive, results=results, relaxed=relaxed, charts=charts)
    (HERE / "realization.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                           encoding="utf-8")


if __name__ == "__main__":
    main()



