import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/seam_forced_slots/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
gaps = load("experiments/relative_support_gap/result.json")["answers"]
prior = load("experiments/seam_cross_hidden/result.json")["results"]
count = 0
for name, branches in report["results"].items():
    record, = gaps[name]
    a, b, d, lo, hi, start, stop = record["windows"]
    t, = record["gaps"]
    base = {tuple(c["touch"]): c for c in prior[name] if c["status"] == "sat"}
    for branch in branches:
        original = base.pop(tuple(branch["touch"]))
        expected = {("read", 1, original["reads"][1]), ("hidden", 1, original["hidden"][1])}
        for side, op in enumerate(original["ops"]):
            expected.update((kind, 83 * side + c, v)
                            for c, v in enumerate(op) if c != v for kind in ("support", "move"))
        assert {tuple(x["query"]) for x in branch["queries"]} == expected
        fixed = {tuple(x["query"]) for x in branch["queries"] if x["status"] == "unsat"}
        assert {("read", 1, 62), ("hidden", 1, 38)} <= fixed
        for case in branch["queries"]:
            if case["status"] == "unsat":
                continue
            assert case["status"] == "sat"
            deck = case["deck"]
            h, other = case["hidden"]
            heads = case["reads"]
            assert len({h, other, *heads}) == 4
            assert sorted(deck) == list(range(83))
            assert h == rows[a][t - 1] and deck[h] == rows[b][t + d - 1]
            assert heads[0] == rows[a][t] and deck[heads[1]] == rows[b][t + d]
            assert all(deck[rows[a][i]] == rows[b][i + d] for i in range(lo, hi))
            post = []
            for op, read, dst, touch in zip(case["ops"], heads, case["destinations"], case["touch"], strict=True):
                assert all(op[op[i]] == i for i in range(83))
                assert sum(i != v for i, v in enumerate(op)) == 4
                assert op[read] == dst and dst in (h, other)
                unused = other if dst == h else h
                assert (op[unused] != unused) == touch
                post.append(op if not post else [deck[i] for i in op])
            mapping = dict(zip(*post))
            assert all(mapping[rows[a][i]] == rows[b][i + d] for i in range(start, stop))
            kind, index, value = case["query"]
            if kind == "read":
                assert heads[1] != value
            elif kind == "hidden":
                assert other != value
            else:
                image = case["ops"][index // 83][index % 83]
                assert image == index % 83 if kind == "support" else image != value
            count += 1
    assert not base
print("PASS: all projection queries covered,", count, "literal counterexamples replayed")
