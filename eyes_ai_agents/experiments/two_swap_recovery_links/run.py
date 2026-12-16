from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import time
import z3

def replay(rows, hidden, extra, width):
    outputs = {}
    for n, row in rows.items():
        deck = list(range(width))
        word = []
        for card in row:
            head = deck.index(card)
            if head == hidden:
                break
            word.append(head)
            deck[head], deck[hidden] = deck[hidden], deck[head]
            a, b = extra[head]
            deck[a], deck[b] = deck[b], deck[a]
        # Re-encode from the recovered read word with a separate slot-map update.
        position = list(range(width))
        for expected, head in zip(row[:len(word)], word, strict=True):
            assert position[expected] == head
            a, b = extra[head]
            movement = {head: hidden, hidden: head}
            if a != b:
                movement.update({a: b, b: a})
            position = [movement.get(slot, slot) for slot in position]
        outputs[n] = word
    return outputs


def solve(rows, groups, width, seconds, shortcuts, unequal=()):
    bits = (width - 1).bit_length()
    sort = z3.BitVecSort(bits)
    solver = z3.Solver()
    solver.set(timeout=seconds * 1000)
    hidden = z3.BitVec("hidden", bits)
    first = z3.Function("first", sort, sort)
    second = z3.Function("second", sort, sort)
    solver.add(z3.ULE(hidden, width - 1))
    heads = {}
    prefixes = {}
    for n, row in rows.items():
        seen = {}
        for t, card in enumerate(row):
            prefix = tuple(row[:t + 1])
            if prefix in prefixes:
                heads[n, t] = prefixes[prefix]
                seen[card] = t
                continue
            read = z3.BitVec(f"h_{n}_{t}", bits)
            a, b = z3.BitVec(f"a_{n}_{t}", bits), z3.BitVec(f"b_{n}_{t}", bits)
            solver.add(a == first(read), b == second(read), z3.ULE(read, width - 1),
                       z3.ULE(b, width - 1), z3.ULE(a, b), read != hidden,
                       a != read, b != read, a != hidden, b != hidden)
            start = seen.get(card)
            pos = z3.BitVecVal(card, bits) if start is None else hidden
            for step in range(0 if start is None else start + 1, t):
                h, x, y = heads[n, step]
                new = z3.BitVec(f"p_{n}_{t}_{step}", bits)
                solver.add(new == z3.If(pos == hidden, h, z3.If(pos == h, hidden,
                           z3.If(pos == x, y, z3.If(pos == y, x, pos)))))
                pos = new
            solver.add(read == pos)
            heads[n, t] = read, a, b
            prefixes[prefix] = heads[n, t]
            seen[card] = t
    for group in groups:
        slots = [heads[tuple(cell)][0] for cell in group if tuple(cell) in heads]
        solver.add(*(slot == slots[0] for slot in slots[1:]))
    for left, right in unequal:
        a = next((heads[tuple(c)][0] for c in left if tuple(c) in heads), None)
        b = next((heads[tuple(c)][0] for c in right if tuple(c) in heads), None)
        if a is not None and b is not None:
            solver.add(a != b)
    if shortcuts:
        for n, row in rows.items():
            for t in range(len(row) - 2):
                h = heads[n, t + 1][0]
                j = heads[n, t + 2][0]
                solver.add((h == j) == (row[t] == row[t + 2]))
                if t + 3 < len(row) and row[t] not in row[t + 1:t + 3]:
                    _, a, b = heads[n, t + 2]
                    target = z3.If(h == a, b, z3.If(h == b, a, h))
                    solver.add((target == heads[n, t + 3][0]) == (row[t] == row[t + 3]))
    print("start", sum(map(len, rows.values())), len(solver.assertions()), flush=True)
    started = time.monotonic()
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic() - started)
    if status == z3.sat:
        model = solver.model()
        h = model.eval(hidden).as_long()
        extra = [(model.eval(first(z3.BitVecVal(slot, bits)), model_completion=True).as_long(),
                  model.eval(second(z3.BitVecVal(slot, bits)), model_completion=True).as_long())
                 for slot in range(width)]
        # Unused heads have unconstrained function values. Canonicalize them to no-op.
        used = {model.eval(read).as_long() for read, _, _ in heads.values()}
        extra = [pair if slot in used else (h, h) for slot, pair in enumerate(extra)]
        word = replay(rows, h, extra, width)
        assert all(len(word[n]) == len(row) for n, row in rows.items())
        assert all(word[n][t] == model.eval(read).as_long() for (n, t), (read, _, _) in heads.items())
        result.update(hidden=h, extra=extra, word=word, used=sorted(used))
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    print("done", result["status"], result["seconds"], flush=True)
    return result





def main():
    toy = {"toy": [0, 1, 2, 0]}
    assert solve(toy, [], 6, 3, shortcuts=True)["status"] == "sat"
    assert solve({"toy": [0, 0]}, [], 6, 3, shortcuts=True)["status"] == "unsat"
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json",
             "experiments/xgak_policy_closure/result.json", "experiments/head_merge_screen/result.json"]
    corpus, lag, policy, screen = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = lag["reports"]["P4/0"]["groups"]
    original = next(p["groups"] for p in policy["policies"] if p["name"] == "P4")
    unequal = [(original[i], original[j]) for i, j, *_ in screen["outcomes"]["P4/0"]["edges"]]
    prefix = solve({n: row[:36] for n, row in rows.items()}, groups, 83, 45,
                   shortcuts=True, unequal=unequal)
    if prefix["status"] == "sat":
        outputs = replay(rows, prefix["hidden"], prefix["extra"], 83)
        used = set(prefix["used"])
        prefix["active_coverage"] = {n: next((i for i, h in enumerate(word) if h not in used), len(word))
                                     for n, word in outputs.items()}
    whole = solve(rows, groups, 83, 120, shortcuts=True, unequal=unequal)
    files += ["experiments/two_swap_recovery_links/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/two_swap_recovery/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, z3=z3.get_version_string(),
        prefix=prefix, full=whole)) + "\n")


if __name__ == "__main__":
    main()
