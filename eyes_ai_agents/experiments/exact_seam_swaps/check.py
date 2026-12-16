import hashlib
import itertools
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def load(p):
    return json.loads((ROOT / p).read_bytes())

report = load("experiments/exact_seam_swaps/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
gaps = load("experiments/relative_support_gap/result.json")["answers"]
for name, (record,) in gaps.items():
    n, m, d, lo, hi, start, stop = record["windows"]
    t, = record["gaps"]
    h, a, bh, ba = rows[n][t - 1], rows[n][t], rows[m][t + d - 1], rows[m][t + d]
    before = dict(zip(rows[n][lo:hi], rows[m][lo + d:hi + d], strict=True))
    after = dict(zip(rows[n][start:stop], rows[m][start + d:stop + d], strict=True))
    assert before[h] == bh
    solver = z3.Solver()
    solver.set(timeout=15000)
    b, p, q, u, v = z3.Ints("b p q u v")
    for x in (b, p, q, u, v):
        solver.add(0 <= x, x < 83)
    solver.add(b != a, b != h, p <= q, u <= v)
    for x, read in [(p, a), (q, a), (u, b), (v, b)]:
        solver.add(x != h, x != read)

    def old_slot(x, head, p, q):
        return z3.If(x == p, q, z3.If(x == q, p,
                     z3.If(x == head, h, z3.If(x == h, head, x))))

    # Eliminate the unknown bijection by comparing every pair of assignments.
    known = [(z3.IntVal(x), y) for x, y in before.items()] + [(b, ba)]
    known.extend((old_slot(old_slot(z3.IntVal(x), a, p, q), b, u, v), y)
                 for x, y in after.items())
    source_pairs = list(itertools.combinations(
        [(x, y, "before") for x, y in before.items()] + [("b", ba, "before")] +
        [(x, y, "after") for x, y in after.items()], 2))
    literals = []
    details = {}
    for i, ((x, y), (xx, yy)) in enumerate(itertools.combinations(known, 2)):
        condition = x == xx if y == yy else x != xx
        if z3.is_true(z3.simplify(condition)):
            continue
        symbol = z3.Bool(f"pair_{i}")
        solver.add(z3.Implies(symbol, condition))
        literals.append(symbol)
        details[str(symbol)] = source_pairs[i]
    status = solver.check(*literals)
    assert status == z3.unsat
    assert all(c["status"] == "unsat" for c in report["results"][name])
    core = solver.unsat_core()
    print(name, "independent injectivity UNSAT, core", len(core))
    print([details[str(item)] for item in core])
print("PASS: all optional flags covered by independent integer-pair model")
