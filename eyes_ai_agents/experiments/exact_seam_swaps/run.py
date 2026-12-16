import hashlib
import json
from pathlib import Path
from itertools import product

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def apply(card, h, head, a, b):
    return {h: head, head: h, **({a: b, b: a} if a != b else {})}.get(card, card)


def constraints(solver, h, head, flag, width, label):
    p, q = [z3.BitVec(f"{label}_{v}", 7) for v in ("p", "q")]
    solver.add(z3.ULE(q, width - 1), z3.ULE(p, q),
               p != h, q != h, p != head, q != head, (p != q) == flag)
    return p, q


def solve(left, right, h, a, other_h, other_a, flags, width):
    solver = z3.Solver()
    solver.set(timeout=15000)
    sort = z3.BitVecSort(7)
    f = z3.Function("f", sort, sort)
    inv = z3.Function("inv", sort, sort)
    b = z3.BitVec("read_b", 7)
    solver.add(z3.ULE(b, width - 1), b != h, b != a)
    extras = [constraints(solver, h, head, flag, width, name)
              for head, flag, name in zip((a, b), flags, ("a", "b"), strict=True)]

    def move(x, head, pair):
        p, q = pair
        return z3.If(x == h, head, z3.If(x == head, h,
                    z3.If(x == p, q, z3.If(x == q, p, x))))

    def bind(x, y):
        solver.add(f(x) == y, inv(y) == x)

    # Numerals passed to UFs are coerced to the declared bit-vector sort.
    for x, y in left:
        bind(x, y)
    bind(h, other_h)
    bind(b, other_a)
    for x, y in right:
        bind(move(move(z3.BitVecVal(x, 7), a, extras[0]), b, extras[1]), y)
    status = solver.check()
    result = dict(status=str(status), flags=flags)
    if status == z3.sat:
        model = solver.model()
        v = model.eval(b).as_long()
        pairs = [[model.eval(node).as_long() for node in pair] for pair in extras]
        mapped = left + [(h, other_h), (v, other_a)] + [
            (apply(apply(x, h, a, *pairs[0]), h, v, *pairs[1]), y) for x, y in right]
        fwd, rev = {}, {}
        for x, y in mapped:
            assert fwd.setdefault(x, y) == y and rev.setdefault(y, x) == x
        result.update(b=v, extras=pairs, partial=sorted(fwd.items()))
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result


def main():
    # Both decks start in the same coordinates at the seam, with distinct reads.
    hidden, a, b = 0, 1, 2
    left = list(enumerate(range(6)))
    right = [(x, apply(apply(x, hidden, a, 3, 4), hidden, b, 3, 3)) for x in range(6)]
    assert solve(left, right, hidden, a, hidden, b, (True, False), 6)["status"] == "sat"
    assert solve(left, right, hidden, a, hidden, b, (False, False), 6)["status"] == "unsat"
    files = ["data/corpus.json", "experiments/relative_support_gap/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    results = {}
    for name, (record,) in prior["answers"].items():
        n, m, d, lo, hi, start, stop = record["windows"]
        t, = record["gaps"]
        left = [(rows[n][i], rows[m][i + d]) for i in range(lo, hi)]
        right = [(rows[n][i], rows[m][i + d]) for i in range(start, stop)]
        inputs = [rows[n][t - 1], rows[n][t], rows[m][t + d - 1], rows[m][t + d]]
        results[name] = [solve(left, right, *inputs, flags, 83)
                         for flags in product((False, True), repeat=2)]
        print(name, inputs, [(r["flags"], r["status"]) for r in results[name]], flush=True)
    files += ["experiments/exact_seam_swaps/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, z3=z3.get_version_string(),
        results=results)) + "\n")


if __name__ == "__main__":
    main()
