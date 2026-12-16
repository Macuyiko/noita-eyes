from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def constraints(rows, groups):
    labels = {tuple(cell): i for i, group in enumerate(groups) for cell in group}

    def label(n, t):
        return labels.get((n, t), (n, t + 1))

    def key(a, b):
        return frozenset((a, b))

    unequal = set()
    events = []
    for n, row in rows.items():
        for t in range(2, len(row) - 1):
            if row[t - 1] != row[t + 1]:
                unequal.add(key(label(n, t - 1), label(n, t)))
        for raw in range(1, len(row) - 3):
            x, a, b, y = row[raw:raw + 4]
            if x == y and x != a and x != b:
                events.append((n, raw, label(n, raw), label(n, raw + 1), label(n, raw + 2)))
                unequal.add(key(label(n, raw), label(n, raw + 1)))
                unequal.add(key(label(n, raw + 1), label(n, raw + 2)))
    return events, unequal


def screen(events, unequal):
    forced = defaultdict(list)
    for n, raw, a, b, d in events:
        if frozenset((a, d)) in unequal:
            forced[b].append((n, raw, a, d))
    bad = []
    for middle, examples in forced.items():
        for (n, t, a, d), (m, u, p, q) in combinations(examples, 2):
            def clash(x, y):
                return frozenset((x, y)) in unequal
            if (clash(a, p) or clash(d, q)) and (clash(a, q) or clash(d, p)):
                bad.append([middle, [n, t], [m, u]])
    return list(forced.items()), bad


def main():
    deck = list(range(5))
    row = [99]
    for head, extra in [(0, None), (1, None), (2, (1, 3)), (3, None)]:
        row.append(deck[head])
        deck[head], deck[4] = deck[4], deck[head]
        if extra:
            a, b = extra
            deck[a], deck[b] = deck[b], deck[a]
    assert row == [99, 0, 1, 2, 0]
    assert constraints({"toy": row}, [])[0] == [("toy", 1, ("toy", 2), ("toy", 3), ("toy", 4))]
    assert screen([("a", 1, 0, 4, 1), ("b", 1, 2, 4, 3)],
                  {frozenset(p) for p in combinations(range(4), 2)})[1]
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    groups = prior["reports"]["P4/0"]["groups"]
    events, unequal = constraints(rows, groups)
    forced, bad = screen(events, unequal)
    print("events", len(events), "forced", len(forced), "contradictions", len(bad))
    files += ["experiments/lag_three_swap/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, events=events, forced=forced,
                                               collisions=bad)) + "\n")


if __name__ == "__main__":
    main()
