import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
SPANS = (("W1", 34, 57), ("W1", 64, 87), ("E2", 39, 62), ("E2", 74, 97), ("E1", 34, 50))


def partitions(n):
    def recurse(prefix):
        if len(prefix) == n:
            yield prefix
        else:
            for group in range(max(prefix, default=-1) + 2):
                yield from recurse((*prefix, group))
    yield from recurse(())


def rows_for(copies, groups):
    equations = []
    for i, j in itertools.combinations(range(len(groups)), 2):
        windows = []
        if groups[i] == groups[j]:
            windows.append((0, min(len(copies[i]), len(copies[j]))))
        if {groups[i], groups[j]} == {groups[0], groups[4]}:
            # The two hidden groups containing the stutter pair have
            # identical increments on the equal-output tail.
            windows.append((3, 16))
        for start, end in windows:
            for tick in range(start + 1, end):
                equation = Counter()
                for key, coeff in ((copies[i][tick], 1), (copies[j][tick], -1),
                                   (copies[i][start], -1), (copies[j][start], 1)):
                    equation[key] += coeff
                terms = tuple((key, value) for key, value in sorted(equation.items()) if value)
                if terms:
                    equations.append(terms)
    return tuple(dict.fromkeys(equations))


def eliminate(equations):
    pivots = {}
    for terms in equations:
        row = [0] * Q
        for col, val in terms:
            row[col] = val % Q
        for col, echelon in sorted(pivots.items()):
            if row[col]:
                factor = row[col]
                row = [(a - factor * b) % Q for a, b in zip(row, echelon)]
        if any(row):
            lead = next(i for i, v in enumerate(row) if v)
            inv = pow(row[lead], -1, Q)
            pivots[lead] = [v * inv % Q for v in row]
    free = [i for i in range(Q) if i not in pivots]
    expression = {i: [int(i == j) for j in free] for i in free}
    for col, row in sorted(pivots.items(), reverse=True):
        coeffs = [0] * len(free)
        for j in range(col + 1, Q):
            if row[j]:
                coeffs = [(a - row[j] * b) % Q for a, b in zip(coeffs, expression[j])]
        expression[col] = coeffs
    seen = {}
    for label in range(Q):
        vector = tuple(expression[label])
        if vector in seen:
            return len(pivots), [seen[vector], label]
        seen[vector] = label
    return len(pivots), None


def extend(copies, groups, equations, width, cap):
    model = cp_model.CpModel()
    symbols = sorted(set().union(*map(set, copies)))
    chart = {c: model.new_int_var(0, Q - 1, f"chart_{c}") for c in symbols}
    model.add_all_different(chart.values())
    model.add(chart[copies[0][0]] == 0)
    selection = [model.new_int_var(0, width - 1, f"input_{t}") for t in range(23)]
    model.add_all_different(selection)
    for terms in equations:
        multiplier = model.new_int_var(-2, 2, "")
        model.add(sum(v * chart[c] for c, v in terms) == Q * multiplier)
    choices = sorted(set(groups))
    representatives = [next(i for i, g in enumerate(groups) if g == group) for group in choices]
    for group, i in zip(choices, representatives):
        # The first copy in a group is full length unless the group
        # consists solely of the short fifth copy.
        for t in range(len(copies[i]) - 1):
            stride = model.new_int_var(width, Q - width, f"step_{group}_{t}")
            wrap = model.new_int_var(-2, 2, "")
            model.add(stride == chart[copies[i][t + 1]] - chart[copies[i][t]]
                      + selection[t] - selection[t + 1] + Q * wrap)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = cap
    solve = solver.solve(model)
    status = solver.status_name(solve)
    if solve not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return status, None
    residue = {label: solver.value(var) for label, var in chart.items()}
    residue.update(zip(sorted(set(range(Q)) - residue.keys()), sorted(set(range(Q)) - set(residue.values()))))
    inputs = [solver.value(v) for v in selection]
    # One distinguished input cycles the hidden states. All other
    # inputs leave them unchanged. Since the fitted word uses each
    # input once, the step table can use the resulting state names.
    trigger = inputs[7]
    group_count = len(choices)
    phases = [sum(p == trigger for p in inputs[:t]) for t in range(len(inputs))]
    moves = {}
    for i, g in enumerate(groups):
        for start, (a, b) in enumerate(zip(copies[i], copies[i][1:])):
            step = (residue[b] - residue[a] + inputs[start] - inputs[start + 1]) % Q
            assert width <= step <= Q - width
            hidden = (g + phases[start]) % group_count
            assert moves.setdefault((hidden, inputs[start]), step) == step
    table = [[moves.get((group, p), width) for p in range(width)] for group in choices]
    key = {"chart": residue, "inputs": inputs, "groups": groups, "steps": table,
           "trigger": trigger, "anchors": [(residue[copy[0]] - inputs[0]) % Q for copy in copies],
           "width": width}
    return status, key


def control():
    # Distinct controller groups, two of which have one separating step
    # and then the same step. The third may drift independently.
    starts = [7, 37, 0, 12, 5]
    # Copies 0 and 1 share a state and differ by a fixed translation.
    # Copy 4 first differs from copy 0, then matches it on the tail.
    groups = (0, 0, 1, 2, 3)
    copies = []
    for i, start in enumerate(starts):
        if i != 4:
            copies.append([(start + t * (27 if i != 3 else 31) + t) % Q for t in range(23)])
        else:
            copies.append([(7 + t * 28 + (1 if t < 3 else 0)) % Q for t in range(16)])
    equations = rows_for(copies, groups)
    assert all(sum(c * x for x, c in eq) % Q == 0 for eq in equations)
    assert eliminate(equations)[1] is None
    return {"groups": groups, "copies": copies}


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    assert sum(map(len, full.values())) == 1036
    copies = [full[panel][start:end] for panel, start, end in SPANS]
    assert copies[0][2] != copies[4][2] and copies[0][3:16] == copies[4][3:16]
    plant = control()
    outcomes = []
    for groups in partitions(5):
        if groups[0] == groups[4]:
            continue
        equations = rows_for(copies, groups)
        rank, collision = eliminate(equations)
        outcomes.append({"groups": groups, "rank": rank, "collision": collision})
    print(Counter((max(out["groups"]) + 1, bool(out["collision"])) for out in outcomes), flush=True)

    attempts = []
    key = None
    for partition in sorted(outcomes, key=lambda out: max(out["groups"])):
        if partition["collision"]:
            continue
        groups = partition["groups"]
        status, key = extend(copies, groups, rows_for(copies, groups), 23, 5)
        attempts.append([groups, status])
        print(groups, status, flush=True)
        if key:
            break
    result = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "spans": SPANS, "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "control": plant, "outcomes": outcomes, "attempts": attempts, "key": key}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
