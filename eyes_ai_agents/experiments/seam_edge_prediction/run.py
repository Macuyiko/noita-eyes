import hashlib
import itertools
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATTERNS = {"all": (0, 0, 0), "both_other": (0, 1, 1),
            "a_prior": (0, 0, 1), "b_prior": (0, 1, 0)}


def solve(before, after, h, a, bh, ba, pattern, caps, width=83, touch=(None, None), probes=()):
    solver = z3.Solver()
    solver.set(timeout=15000)
    bits = 7
    sort = z3.BitVecSort(bits)
    b, other = z3.BitVecs("read_b other_hidden", bits)
    solver.add(z3.ULE(b, width - 1), z3.ULE(other, width - 1),
               b != a, b != h, other != h, other != a, other != b)
    pool = [h, other]
    destinations = [pool[choice] for choice in PATTERNS[pattern][1:]]
    f = z3.Function("relative", sort, sort)
    inv = z3.Function("inverse", sort, sort)

    def movement(name, read, dst, limit):
        p, q = z3.BitVecs(f"{name}p {name}q", bits)
        solver.add(z3.ULE(p, q), z3.ULE(q, width - 1),
                   p != read, q != read, p != dst, q != dst)
        if limit == 1:
            solver.add(p == q)

        def apply(x):
            return z3.If(x == read, dst, z3.If(x == dst, read,
                         z3.If(x == p, q, z3.If(x == q, p, x))))
        return apply

    A, B = [movement(name, read, dst, limit)
            for name, read, dst, limit in zip(("A", "B"), (a, b), destinations, caps, strict=True)]
    for move, dest, flag in zip((A, B), destinations, touch, strict=True):
        unused = z3.If(dest == h, other, h)
        if flag is not None:
            solver.add((move(unused) != unused) == flag)
    constraints = before + [(h, bh), (b, ba)]
    constraints += [(B(A(z3.BitVecVal(x, bits))), y) for x, y in after]
    for x, y in constraints:
        solver.add(f(x) == y, inv(y) == x)
    for side, x, y, equal in probes:
        src = z3.BitVecVal(x, bits)
        if side == "after":
            src = B(A(src))
        target = f(src)
        solver.add(z3.ULE(target, width - 1), inv(target) == src)
        solver.add(target == y if equal else target != y)
        constraints.append((src, target))
    status = solver.check()
    result = dict(pattern=pattern, caps=caps, touch=touch, status=str(status))
    if status == z3.sat:
        model = solver.model()
        concrete = lambda x: x if isinstance(x, int) else model.eval(x).as_long()
        move = [[concrete(op(z3.BitVecVal(i, bits))) for i in range(width)] for op in (A, B)]
        mappings = [(concrete(x), concrete(y)) for x, y in constraints]
        deck = dict(mappings)
        assert all(deck[x] == y for x, y in mappings)
        assert len(set(deck.values())) == len(deck)
        deck.update(zip(sorted(set(range(width)) - deck.keys()),
                        sorted(set(range(width)) - set(deck.values())), strict=True))
        result.update(deck=[deck[i] for i in range(width)], ops=move,
                      reads=[a, concrete(b)], hidden=[h, concrete(other)],
                      destinations=list(map(concrete, destinations)))
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result




def main():
    identity = list(enumerate(range(6)))
    after = list(enumerate([1, 0, 3, 2, 4, 5]))
    assert solve(identity, after, 0, 1, 0, 3, "a_prior", (1, 1), 6,
                 probes=[("after", 0, 1, True)])["status"] == "sat"
    assert solve(identity, after, 0, 1, 0, 3, "a_prior", (1, 1), 6,
                 probes=[("after", 0, 1, False)])["status"] == "unsat"
    files = ["data/corpus.json", "experiments/relative_support_gap/result.json",
             "experiments/seam_cross_hidden/result.json"]
    corpus, gaps, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    results = {}
    for name, cases in prior["results"].items():
        record, = gaps["answers"][name]
        n, m, d, lo, hi, start, stop = record["windows"]
        t, = record["gaps"]
        before = list(zip(rows[n][lo:hi], rows[m][lo + d:hi + d]))
        after = list(zip(rows[n][start:stop], rows[m][start + d:stop + d]))
        args = rows[n][t - 1], rows[n][t], rows[m][t + d - 1], rows[m][t + d]
        left = ("before", rows[n][lo - 1], rows[m][lo - 1 + d])
        right = ("after", rows[n][stop], rows[m][stop + d])
        tests = [[(*pair, flag)] for pair in (left, right) for flag in (False, True)]
        tests.append([(*left, True), (*right, True)])
        results[name] = []
        for case in cases:
            if case["status"] != "sat":
                continue
            answers = [dict(probes=probe, **solve(before, after, *args, case["pattern"],
                       (2, 2), touch=case["touch"], probes=probe)) for probe in tests]
            print(name, case["touch"], left, right, [r["status"] for r in answers])
            results[name].append(dict(touch=case["touch"], answers=answers))
    files += ["experiments/seam_edge_prediction/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/seam_cross_hidden/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=results,
        z3=z3.get_version_string())) + "\n")


if __name__ == "__main__":
    main()
