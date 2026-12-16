import itertools
import json
from pathlib import Path

from pysat.solvers import Minisat22

from decoder import edges, inputs, previous, table
from run import HERE, SOURCE, digest


def solve(rows, tied, flips, shared, supplied=None):
    positions = [(p, i) for p, row in rows.items() for i in range(len(row))]
    variables = {x: j for j, x in enumerate(positions, 1)}
    lookup = {(p, i): x for p, row in rows.items() for i, x in enumerate(row)}
    functions = {x: (2*j+len(variables)+1, 2*j+len(variables)+2)
                 for j, x in enumerate(sorted(set(lookup.values())))}
    formula = []

    def add_rule(a, b):
        loc = sorted({*a, *b})
        for bits in itertools.product((0, 1), repeat=len(loc)):
            values = dict(zip(loc, bits))
            def equal(pair):
                x, y = pair
                return lookup[x] == lookup[y] and values[x] == values[y]

            if equal(a) != equal(b):
                formula.append([variables[x] * (1 - 2*bit)
                                for x, bit in zip(loc, bits)])

    if flips:
        for f, g in functions.values():
            formula.extend(([f, g], [-f, -g]))
    for x in edges(rows):
        a, b = variables[previous(x)], variables[x]
        f, g = functions[lookup[x]]
        formula.extend(([a, -f, b], [a, f, -b], [-a, -g, b], [-a, g, -b]))
    if shared:
        # The update rules admit a simultaneous interchange of both bit names.
        assert len({row[1] for row in rows.values()}) == 1
        formula.extend([-variables[p, 1]] for p in rows)
    if supplied is not None:
        formula.extend([variables[x] * (1 if x in supplied else -1)] for x in positions)
    for group in tied:
        for a, b in itertools.combinations(group, 2):
            add_rule((previous(a), previous(b)), (a, b))
    with Minisat22(bootstrap_with=formula) as solver:
        solver.conf_budget(100000)
        result = solver.solve_limited()
        if result is not True:
            return dict(status=result, clauses=len(formula))
        positive = {x for x in solver.get_model() if x > 0}
    second = {x for x in positions if variables[x] in positive}
    key = {x: [int(f in positive), int(g in positive)] for x, (f, g) in functions.items()}
    replayed = {}
    for p, row in rows.items():
        bit = int((p, 0) in second)
        replayed[p] = [bit]
        for x in row[1:]:
            bit = key[x][bit]
            replayed[p].append(bit)
        assert replayed[p] == [int((p, i) in second) for i in range(len(row))]
    if shared:
        assert len({v[1] for v in replayed.values()}) == 1
    decoding = table(rows, tied, second)
    return dict(status=result, clauses=len(formula), bits=replayed, functions=key,
                distinct_states=len({(lookup[x], x in second) for x in positions}),
                function_counts={str(f): list(key.values()).count(list(f))
                                 for f in itertools.product((0, 1), repeat=2)},
                decode=decoding)


def plant():
    rows, known = {}, set()
    word = [1, 2, 2, 1, 2, 1, 1, 2] * 4
    for p, x, bit in (("a", 0, 0), ("b", 1, 1), ("c", 2, 0)):
        rows[p] = [x]
        if bit:
            known.add((p, 0))
        for i, step in enumerate(word, 1):
            x = (x + (step if bit == 0 else -step)) % 7
            bit ^= int(x in (0, 2))
            rows[p].append(x)
            if bit:
                known.add((p, i))
    ties = tuple(tuple((p, i) for p in rows) for i in range(1, len(word)+1))
    a = solve(rows, ties, True, False, known)
    b = solve(rows, ties, True, False)
    assert all(r["status"] and "codes" in r["decode"] for r in (a, b))
    # An observed reset is compatible with reversible full-state moves
    # when distinct source bits lead to distinct destination eyes.
    rows = {"a": [0, 1], "b": [0, 2], "c": [3, 1]}
    ties = ((("a", 1), ("b", 1)),)
    known = {("b", 0), ("c", 0)}
    c = solve(rows, ties, False, False, known)
    d = solve(rows, ties, True, False, known)
    assert c["status"] and "codes" in c["decode"] and d["status"] is False
    return dict(parity_known=a, parity_blind=b, reset_known=c)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {}
    for name, partition in inputs().items():
        cases.setdefault(partition, []).append(name)
    results = []
    for ties, names in cases.items():
        for shared, flips in itertools.product((False, True), repeat=2):
            r = solve(rows, ties, flips, shared)
            results.append(dict(cases=names, shared=shared, flips_only=flips, **r))
            if names[0].startswith("windows"):
                print(names[0], shared, flips, r["status"], r.get("distinct_states"),
                      r.get("function_counts"), r.get("decode", {}).get("codes"))
    outcomes = {str((shared, flip, s)): sum(r["shared"] == shared and r["flips_only"] == flip
                                          and r["status"] is s for r in results)
                for shared, flip, s in itertools.product((False, True), (False, True), (True, False, None))}
    result = dict(hashes={p.name: digest(p) for p in
                  (SOURCE, Path(__file__), HERE / "run.py", HERE / "decoder.py", HERE / "BIT_PLAN.md")},
                  coordinates="zero-based header-inclusive, input at destination",
                  controls=plant(), summary=outcomes, results=results)
    (HERE / "bit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(outcomes)


if __name__ == "__main__":
    main()
