import hashlib
import json
from pathlib import Path
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def solve(rows, begin, end, before, after, groups, width=83, seam=False, exceptional=None):
    solver = z3.Solver()
    solver.set(timeout=600000 if seam else 5000)
    bits = (width - 1).bit_length()
    bv = z3.BitVecSort(bits)
    hidden = z3.BitVecs("h0 h1", bits)
    solver.add(hidden[0] != hidden[1], *(z3.ULE(h, width - 1) for h in hidden))
    choose = z3.Function("dest", bv, z3.BoolSort())
    rare = z3.BitVec("exceptional", bits) if seam else exceptional
    extra = [z3.Function(name, bv, bv) for name in ("p", "q")]
    first = next(iter(begin))
    parent = {}

    def representative(cell):
        parent.setdefault(cell, cell)
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, t, b, u in before:
        parent[representative((a, rows[a][t]))] = representative((b, rows[b][u]))
    for n in begin:
        for card in rows[n][begin[n]:end[n]]:
            representative((n, card))
    for a, t, b, u in after:
        representative((a, rows[a][t]))
        representative((b, rows[b][u]))
    if seam:
        representative(("E4", 38))
        representative(("E4", 62))
    fixed = {}
    for n, card in parent:
        if n == first:
            assert fixed.setdefault(representative((n, card)), card) == card
    variables = {}
    starts = {n: {} for n in begin}
    for n, card in parent:
        root = representative((n, card))
        if root in fixed:
            starts[n][card] = z3.BitVecVal(fixed[root], bits)
        else:
            if root not in variables:
                variables[root] = z3.BitVec(f"d_{root[0]}_{root[1]}", bits)
                solver.add(z3.ULE(variables[root], width - 1))
            starts[n][card] = variables[root]
    for n, cards in starts.items():
        assert len(set(cards.values())) == len(cards)
        values = list(cards.values())
        if len(values) > 1:
            solver.add(z3.Distinct(values))
    updates = {}
    cache = {}

    def position(n, raw, card):
        key = n, raw, card
        if key not in cache:
            if raw == begin[n]:
                cache[key] = starts[n][card]
            else:
                old = position(n, raw - 1, card)
                h, dest, p, q = updates[n, raw - 1]
                new = z3.BitVec(f"s_{n}_{raw}_{card}", bits)
                solver.add(new == z3.If(old == h, dest, z3.If(old == dest, h,
                                      z3.If(old == p, q, z3.If(old == q, p, old)))))
                cache[key] = new
        return cache[key]

    for n in begin:
        for raw in range(begin[n], end[n]):
            h = position(n, raw, rows[n][raw])
            dest = (z3.If(h == rare, hidden[0], hidden[1]) if rare is not None
                    else z3.If(choose(h), hidden[1], hidden[0]))
            p, q = (function(h) for function in extra)
            solver.add(h != hidden[0], h != hidden[1], z3.ULE(p, q),
                       z3.ULE(q, width - 1), p != h, q != h, p != dest, q != dest)
            updates[n, raw] = h, dest, p, q

    for edges, boundary in ((after, end),):
        for a, t, b, u in edges:
            solver.add(position(a, boundary[a], rows[a][t]) ==
                       position(b, boundary[b], rows[b][u]))
    for group in groups:
        cells = [updates[tuple(cell)][0] for cell in group if tuple(cell) in updates]
        if cells:
            solver.add(*(x == cells[0] for x in cells[1:]))
    if seam:
        a, da, p, q = updates["E4", 68]
        b, db, u, v = updates["E5", 69]
        solver.add(a != b, da == hidden[1], db == hidden[1], p != q, u != v,
                   rare == updates["E4", 67][0],
                   position("E4", 68, 38) == hidden[1], position("E4", 68, 62) == b,
                   z3.Xor(z3.Or(p == hidden[0], q == hidden[0]),
                          z3.Or(u == hidden[0], v == hidden[0])))
    start = time.monotonic()
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic() - start,
                  assertions=len(solver.assertions()), initial_variables=len(variables),
                  represented={n: len(p) for n, p in starts.items()})
    if status == z3.sat:
        model = solver.model()
        def value(x):
            return model.eval(x, model_completion=True).as_long()
        completed = {}
        for n, slots in starts.items():
            if n == first:
                completed[n] = list(range(width))
                continue
            placed = {card: value(slot) for card, slot in slots.items()}
            placed.update(zip(sorted(set(range(width)) - placed.keys()),
                              sorted(set(range(width)) - set(placed.values())), strict=True))
            completed[n] = [placed[i] for i in range(width)]
        result.update(hidden=list(map(value, hidden)),
                      exceptional=value(rare) if rare is not None else None,
                      starts=completed,
                      operations={n: [list(map(value, updates[n, t])) for t in range(begin[n], end[n])]
                                  for n in begin})
    if status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result


def main():
    toy = {"a": [0, 1, 4], "b": [0, 1, 4], "c": [0, 1, 4]}
    fixture = solve(toy, {n: 0 for n in toy}, {n: 3 for n in toy},
                    [("a", 0, "b", 0), ("a", 0, "c", 0)], [],
                    [[(n, t) for n in toy] for t in range(3)], 6)
    assert fixture["status"] == "sat"
    special = solve({"a": [0, 1, 4]}, {"a": 0}, {"a": 3}, [], [], [], 6, exceptional=0)
    assert special["status"] == "sat"
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/single_group_repairs/result.json"]
    corpus, policy, split = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    repair, = [c for c in split["answers"] if c["common"]["status"] == "NO_COLLISION"]
    groups = [g for i, g in enumerate(groups) if i != repair["group"]] + repair["parts"]
    raw_groups = [[(n, t + 1) for n, t in group] for group in groups]
    label = {cell: i for i, g in enumerate(raw_groups) for cell in g}
    left = [("E4", "E5", 51, 65, 1), ("E4", "W4", 51, 65, 2),
            ("W4", "E5", 36, 67, -1)]
    right = [("E4", "E5", 69, 98, 1), ("E4", "W4", 69, 101, 3),
             ("W4", "E5", 71, 101, -2)]

    def edges(windows):
        out = [(a, t, b, t + d) for a, b, lo, hi, d in windows for t in range(lo, hi)]
        assert all(label[a, t] == label[b, u] for a, t, b, u in out)
        return out

    begin = {"E4": 65, "E5": 66, "W4": 67}
    end = {"E4": 69, "E5": 70, "W4": 72}
    print("starting 600-second bridge solve", flush=True)
    result = solve(rows, begin, end, edges(left), edges(right), raw_groups, seam=True)
    print(result["status"], result["seconds"], result["assertions"], result["initial_variables"])
    files += ["experiments/exception_bridge/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, result=result,
        fixture=fixture, special=special, begin=begin, end=end, left=left, right=right)) + "\n")


if __name__ == "__main__":
    main()
