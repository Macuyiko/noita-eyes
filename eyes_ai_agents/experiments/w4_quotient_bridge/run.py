import hashlib
import json
from pathlib import Path
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def solve(rows, begin, end, before, after, groups, width=83, seam=False, support=None, budget=None, physical=None, named_count=None):
    solver = z3.Solver()
    solver.set(timeout=120000 if physical is not None else 5000)
    physical = list(range(width)) if physical is None else physical
    coordinate = {card: i for i, card in enumerate(physical)}
    limit = len(physical) - 1
    bits = limit.bit_length()
    bv = z3.BitVecSort(bits)
    hidden = z3.BitVecs("h0 h1", bits)
    solver.add(hidden[0] != hidden[1], *(z3.ULE(h, limit) for h in hidden))
    choose = z3.Function("dest", bv, z3.BoolSort())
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
            starts[n][card] = z3.BitVecVal(coordinate[fixed[root]], bits)
        else:
            if root not in variables:
                variables[root] = z3.BitVec(f"d_{root[0]}_{root[1]}", bits)
                solver.add(z3.ULE(variables[root], limit))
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
            dest = z3.If(choose(h), hidden[1], hidden[0])
            p, q = (function(h) for function in extra)
            solver.add(h != hidden[0], h != hidden[1], z3.ULE(p, q),
                       z3.ULE(q, limit), p != h, q != h, p != dest, q != dest)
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
                   updates["E4", 67][1] == hidden[0],
                   position("E4", 68, 38) == hidden[1], position("E4", 68, 62) == b,
                   z3.Xor(z3.Or(p == hidden[0], q == hidden[0]),
                          z3.Or(u == hidden[0], v == hidden[0])))
    if support is not None:
        solver.add(hidden[0] == coordinate[14])
        extras = [p != q for _, _, p, q in updates.values()]
        solver.add(z3.PbEq([(flag, 1) for flag in extras], budget))
        # A no-op endpoint must not count toward the footprint.
        used = [(h, z3.BoolVal(True)) for h in hidden]
        for h, _, p, q in updates.values():
            used.extend(((h, z3.BoolVal(True)), (p, p != q), (q, p != q)))
        seen = [z3.And(active, *(z3.Or(z3.Not(prior), x != y)
                                for y, prior in used[:i]))
                for i, (x, active) in enumerate(used)]
        solver.add(z3.PbGe([(flag, 1) for flag in seen], 20))
        for slot in support:
            solver.add(z3.Or(*(z3.And(active, x == coordinate[slot]) for x, active in used)))
    if named_count is not None:
        for index, (x, active) in enumerate(used):
            for anon in range(named_count + 1, len(physical)):
                earlier = [z3.And(live, y == anon - 1) for y, live in used[:index]]
                solver.add(z3.Implies(z3.And(active, x == anon), z3.Or(*earlier)))
    print("starting", budget, len(solver.assertions()), len(physical), flush=True)
    start = time.monotonic()
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic() - start,
                  assertions=len(solver.assertions()), initial_variables=len(variables),
                  represented={n: len(p) for n, p in starts.items()})
    if status == z3.sat:
        model = solver.model()
        def value(x):
            return physical[model.eval(x, model_completion=True).as_long()]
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
                      starts=completed,
                      operations={n: [list(map(value, updates[n, t])) for t in range(begin[n], end[n])]
                                  for n in begin})
    if status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result




def main():
    toy = {"a": [0, 1, 4], "b": [0, 1, 4]}
    fixture = solve(toy, {n: 0 for n in toy}, {n: 3 for n in toy},
                    [("a", 0, "b", 0)], [], [[(n, t) for n in toy] for t in range(3)], 6)
    assert fixture["status"] == "sat"
    files = ["data/corpus.json", "experiments/w4_bridge_support/result.json",
             "experiments/bridge_mandatory_slots/result.json"]
    corpus, bridge, mandatory = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    begin = dict(zip(("W4", "E5"), bridge["left"]))
    end = dict(zip(("W4", "E5"), bridge["right"]))
    def edges(window):
        a, b, lo, hi, d = window
        return [(a, t, b, t + d) for t in range(lo, hi)]
    before, after = [edges(bridge[key]) for key in ("before", "after")]
    named = {rows["W4"][t] for _, t, _, _ in before + after}
    named.update(rows["W4"][begin["W4"]:end["W4"]])
    named.add(14)
    required = set(map(int, bridge["moved"])) | set(mandatory["mandatory"].values())
    assert len(required) == 18 and required <= named
    anon = sorted(set(range(83)) - named)[:23 - len(required)]
    physical = sorted(named) + anon
    result = solve(rows, begin, end, before, after, [], support=list(map(int, bridge["moved"])),
                   budget=7, physical=physical, named_count=len(named))
    print(result["status"], result["seconds"], flush=True)
    files += ["experiments/w4_quotient_bridge/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results={"7": result},
        fixture=fixture, begin=begin, end=end, physical=physical, named_count=len(named))) + "\n")


if __name__ == "__main__":
    main()
