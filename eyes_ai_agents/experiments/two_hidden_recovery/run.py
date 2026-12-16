from bisect import bisect_left
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def solve(rows, groups, width, seconds, seam=False):
    bits = (width - 1).bit_length()
    sort = z3.BitVecSort(bits)
    solver = z3.Solver()
    solver.set(timeout=seconds * 1000)
    h0, h1 = z3.BitVecs("h0 h1", bits)
    solver.add(h0 != h1, z3.ULE(h0, width - 1), z3.ULE(h1, width - 1))
    bank = z3.Function("bank", sort, z3.BoolSort())
    left = z3.Function("left", sort, sort)
    right = z3.Function("right", sort, sort)
    reads = {}
    prefixes = {}
    hits = defaultdict(list)
    cache = {}

    def position(n, t, card):
        key = n, t, card
        if key in cache:
            return cache[key]
        times = hits[n, card]
        index = bisect_left(times, t)
        if index:
            earlier = times[index - 1]
            start, pos = earlier + 1, reads[n, earlier][1]
        else:
            start, pos = 0, z3.BitVecVal(card, bits)
        for i in range(start, t):
            head, dst, a, b = reads[n, i]
            moved = z3.BitVec(f"p_{n}_{t}_{card}_{i}", bits)
            solver.add(moved == z3.If(pos == head, dst, z3.If(pos == dst, head,
                                      z3.If(pos == a, b, z3.If(pos == b, a, pos)))))
            pos = moved
        cache[key] = pos
        return pos

    for n, row in rows.items():
        for t, card in enumerate(row):
            prefix = tuple(row[:t + 1])
            if prefix not in prefixes:
                head, a, b = z3.BitVecs(f"r_{n}_{t} a_{n}_{t} b_{n}_{t}", bits)
                dst = z3.If(bank(head), h1, h0)
                solver.add(head == position(n, t, card), z3.ULE(head, width - 1),
                           head != h0, head != h1, a == left(head), b == right(head),
                           z3.ULE(a, b), z3.ULE(b, width - 1),
                           a != head, b != head, a != dst, b != dst)
                prefixes[prefix] = head, dst, a, b
            reads[n, t] = prefixes[prefix]
            hits[n, card].append(t)
    for group in groups:
        observed = [reads[tuple(cell)][0] for cell in group if tuple(cell) in reads]
        for head in observed[1:]:
            solver.add(head == observed[0])
    if seam:
        a, dst_a, p, q = reads["E4", 67]
        b, dst_b, u, v = reads["E5", 68]
        solver.add(reads["E4", 66][1] == h0, dst_a == h1, dst_b == h1,
                   a != b, p != q, u != v,
                   z3.Xor(z3.Or(p == h0, q == h0), z3.Or(u == h0, v == h0)),
                   position("E4", 67, 38) == h1,
                   position("E4", 67, 62) == b)
    print("start", sum(map(len, rows.values())), len(solver.assertions()), flush=True)
    start = time.monotonic()
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic() - start,
                  assertions=len(solver.assertions()))
    if status == z3.sat:
        model = solver.model()
        concrete = lambda x: model.eval(x, model_completion=True).as_long()
        hidden = [concrete(h0), concrete(h1)]
        words = {n: [concrete(reads[n, t][0]) for t in range(len(row))]
                 for n, row in rows.items()}
        updates = {}
        for values in reads.values():
            head, dst, p, q = map(concrete, values)
            updates[head] = [dst, p, q]
        result.update(hidden=hidden, words=words, updates=updates)
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    print("done", result["status"], result["seconds"], flush=True)
    return result


def main():
    fixture = {}
    for n, word in [("a", [0, 1, 2, 0, 1, 2]), ("b", [0, 1, 2, 1, 2, 0])]:
        deck = list(range(7))
        row = []
        for h in word:
            row.append(deck[h])
            dst = 5 + h % 2
            deck[dst], deck[h] = deck[h], deck[dst]
            if h == 1:
                deck[3], deck[5] = deck[5], deck[3]
        fixture[n] = row
    toy = solve(fixture, [[("a", 0), ("b", 0)]], 7, 4)
    assert toy["status"] == "sat"
    assert solve({"a": [0, 0]}, [], 7, 4)["status"] == "unsat"
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/single_group_repairs/result.json", "experiments/seam_forced_slots/result.json"]
    corpus, policy, split, anchors = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    full = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    selected, = [s for s in split["answers"] if s["common"]["status"] == "NO_COLLISION"]
    groups = [g for i, g in enumerate(full) if i != selected["group"]] + selected["parts"]
    assert all({("read", 1, 62), ("hidden", 1, 38)} <=
               {tuple(r["query"]) for r in branch["queries"] if r["status"] == "unsat"}
               for branch in anchors["results"]["retained"])
    pair = solve({n: rows[n] for n in ("E4", "E5")}, groups, 83, 45, seam=True)
    full = solve(rows, groups, 83, 120, seam=True)
    files += ["experiments/two_hidden_recovery/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, pair=pair, full=full,
        fixture=dict(rows=fixture, witness=toy), z3=z3.get_version_string())) + "\n")


if __name__ == "__main__":
    main()
