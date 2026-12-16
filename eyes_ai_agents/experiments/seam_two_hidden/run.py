import hashlib
import itertools
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATTERNS = {"all": (0, 0, 0), "both_other": (0, 1, 1),
            "a_prior": (0, 0, 1), "b_prior": (0, 1, 0)}


def solve(before, after, h, a, bh, ba, pattern, caps, width=83):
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
    constraints = before + [(h, bh), (b, ba)]
    constraints += [(B(A(z3.BitVecVal(x, bits))), y) for x, y in after]
    for x, y in constraints:
        solver.add(f(x) == y, inv(y) == x)
    status = solver.check()
    result = dict(pattern=pattern, caps=caps, status=str(status))
    if status == z3.sat:
        model = solver.model()
        concrete = lambda x: x if isinstance(x, int) else model.eval(x).as_long()
        move = [[concrete(op(z3.BitVecVal(i, bits))) for i in range(width)] for op in (A, B)]
        mappings = [(concrete(x), y) for x, y in constraints]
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
    assert solve(identity, list(enumerate([1, 0, 3, 2, 4, 5])),
                 0, 1, 0, 3, "a_prior", (1, 1), 6)["status"] == "sat"
    files = ["data/corpus.json", "experiments/relative_support_gap/result.json",
             "experiments/seam_swap_budget/result.json"]
    corpus, gaps, single = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    result = {}
    for name in ("P4", "retained", "P4_data"):
        r, = gaps["answers"][name]
        n, m, d, lo, hi, start, stop = r["windows"]
        t, = r["gaps"]
        before = list(zip(rows[n][lo:hi], rows[m][lo + d:hi + d]))
        after = list(zip(rows[n][start:stop], rows[m][start + d:stop + d]))
        args = rows[n][t - 1], rows[n][t], rows[m][t + d - 1], rows[m][t + d]
        result[name] = [solve(before, after, *args, pattern, caps)
                        for pattern, caps in itertools.product(PATTERNS, itertools.product((1, 2), repeat=2))]
        assert all(r["status"] == "unsat" for r in result[name] if r["pattern"] == "all")
        print(name, [(r["pattern"], r["caps"], r["status"]) for r in result[name] if r["status"] != "unsat"])
    files += ["experiments/seam_two_hidden/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=result,
        z3=z3.get_version_string())) + "\n")


if __name__ == "__main__":
    main()
