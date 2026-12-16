import hashlib
from itertools import combinations
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def test(left, right, h, a, bh, ba, caps, width=83):
    solver = z3.Solver()
    solver.set(timeout=15000)
    bv = z3.BitVecSort(7)
    r = z3.Function("r", bv, bv)
    inverse = z3.Function("inverse", bv, bv)
    b = z3.BitVec("b", 7)
    solver.add(z3.ULE(b, width - 1), b != h, b != a)

    def shuffle(label, read, cap):
        if cap is None:
            f = z3.Function(label, bv, bv)
            solver.add(f(h) == read, f(read) == h)
            for i in range(width):
                solver.add(z3.ULE(f(i), width - 1), f(f(i)) == i)
            return f
        pairs = [(z3.BitVec(f"{label}{i}p", 7), z3.BitVec(f"{label}{i}q", 7))
                 for i in range(cap - 1)]
        for p, q in pairs:
            solver.add(z3.ULE(p, q), z3.ULE(q, width - 1),
                       p != h, q != h, p != read, q != read)
        for (p, q), (u, v) in combinations(pairs, 2):
            solver.add(z3.Implies(z3.And(p != q, u != v),
                                  z3.And(p != u, p != v, q != u, q != v)))

        def apply(x):
            y = z3.If(x == h, read, z3.If(x == read, h, x))
            for p, q in pairs:
                y = z3.If(p == q, y, z3.If(x == p, q, z3.If(x == q, p, y)))
            return y

        return apply

    a_move = shuffle("A", a, caps[0])
    b_move = shuffle("B", b, caps[1])

    def constrain(x, y):
        solver.add(r(x) == y, inverse(y) == x)

    for x, y in left:
        constrain(x, y)
    constrain(h, bh)
    constrain(b, ba)
    for x, y in right:
        constrain(b_move(a_move(z3.BitVecVal(x, 7))), y)
    status = solver.check()
    out = dict(caps=caps, status=str(status))
    if status == z3.sat:
        model = solver.model()
        operations = [[model.eval(move(z3.BitVecVal(i, 7))).as_long() for i in range(width)]
                      for move in (a_move, b_move)]
        given = left + [(h, bh), (model.eval(b).as_long(), ba)] + [
            (operations[1][operations[0][x]], y) for x, y in right]
        deck = dict(given)
        assert all(deck[x] == y for x, y in given)
        assert len(set(deck.values())) == len(deck)
        unused = sorted(set(range(width)) - set(deck.values()))
        deck.update(zip(sorted(set(range(width)) - deck.keys()), unused, strict=True))
        out.update(read_b=model.eval(b).as_long(), operations=operations,
                   deck_b=[deck[i] for i in range(width)],
                   swaps=[sum(i != x for i, x in enumerate(op)) // 2 for op in operations])
    elif status == z3.unknown:
        out["reason"] = solver.reason_unknown()
    return out


def main():
    left = list(enumerate(range(6)))
    right = list(enumerate([1, 2, 0, 4, 3, 5]))
    assert test(left, right, 0, 1, 0, 2, (2, 1), 6)["status"] == "sat"
    assert test(left, right, 0, 1, 0, 2, (1, 1), 6)["status"] == "unsat"
    files = ["data/corpus.json", "experiments/relative_support_gap/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    results = {}
    for name in ("P4", "retained"):
        record, = prior["answers"][name]
        n, m, d, lo, hi, start, stop = record["windows"]
        t, = record["gaps"]
        left = list(zip(rows[n][lo:hi], rows[m][lo + d:hi + d]))
        right = list(zip(rows[n][start:stop], rows[m][start + d:stop + d]))
        args = rows[n][t - 1], rows[n][t], rows[m][t + d - 1], rows[m][t + d]
        results[name] = [test(left, right, *args, caps) for caps in
                         ((1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (3, 3), (None, 1), (1, None), (None, None))]
        print(name, [(r["caps"], r["status"], r.get("swaps")) for r in results[name]], flush=True)
    files += ["experiments/seam_swap_budget/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=results,
        z3=z3.get_version_string())) + "\n")


if __name__ == "__main__":
    main()
