import hashlib
import itertools
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/seam_cross_hidden/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
gaps = load("experiments/relative_support_gap/result.json")["answers"]
for name, cases in report["results"].items():
    r, = gaps[name]
    a, b, d, lo, hi, start, stop = r["windows"]
    t, = r["gaps"]
    assert {tuple(case["touch"]) for case in cases} == set(itertools.product((False, True), repeat=2))
    for case in cases:
        if case["status"] != "sat":
            assert case["status"] == "unsat"
            continue
        deck_a, deck_b = list(range(83)), case["deck"]
        assert sorted(deck_b) == deck_a
        read_a, read_b = case["reads"]
        h, other = case["hidden"]
        assert len({read_a, read_b, h, other}) == 4
        assert deck_a[h] == rows[a][t - 1] and deck_b[h] == rows[b][t + d - 1]
        assert deck_a[read_a] == rows[a][t] and deck_b[read_b] == rows[b][t + d]
        assert all(deck_b[rows[a][i]] == rows[b][i + d] for i in range(lo, hi))
        dest_a, dest_b = case["destinations"]
        flags = (dest_a == h, dest_b == h)
        assert flags == {"all": (True, True), "both_other": (False, False),
                         "a_prior": (True, False), "b_prior": (False, True)}[case["pattern"]]
        for op, dst, touches in zip(case["ops"], case["destinations"], case["touch"], strict=True):
            unused = other if dst == h else h
            assert (op[unused] != unused) == touches
        post = []
        for deck, op, read, dst, cap in zip((deck_a, deck_b), case["ops"], case["reads"],
                                           case["destinations"], case["caps"], strict=True):
            assert dst in (h, other)
            assert op[read] == dst and op[dst] == read
            assert all(op[op[i]] == i for i in range(83))
            assert sum(i != j for i, j in enumerate(op)) == 2 * cap
            post.append([deck[i] for i in op])
        rel = dict(zip(*post))
        assert all(rel[rows[a][i]] == rows[b][i + d] for i in range(start, stop))
print("PASS: coverage, cross-hidden flags and literal seam replay")
