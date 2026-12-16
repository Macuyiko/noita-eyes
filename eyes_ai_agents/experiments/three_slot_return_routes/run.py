import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def intervals(row, start=0):
    latest = {}
    spans = []
    for j, label in enumerate(row, start):
        if label in latest:
            spans.append((latest[label], j))
        latest[label] = j
    return spans


def eligible(span):
    a, b = span
    return {(a, j) for j in range(a + 1, b)} | {(j, b) for j in range(a + 1, b)}


def crossing(x, y):
    a, b = x
    c, d = y
    return a < c < b < d or c < a < d < b


def pack(spans):
    # Close the previous return before opening the next one at a shared cell.
    ordered = sorted((pos, event, k) for k, (a, b) in enumerate(spans)
                     for pos, event in ((a, 1), (b, 0)))
    right = {k: p for p, (_, event, k) in enumerate(ordered) if event == 0}

    @lru_cache(None)
    def best(lo, hi):
        if lo >= hi:
            return ()
        _, opening, k = ordered[lo]
        omit = best(lo + 1, hi)
        if not opening or right[k] >= hi:
            return omit
        end = right[k]
        include = (k,) + best(lo + 1, end) + best(end + 1, hi)
        return include if len(include) >= len(omit) else omit

    selected = [spans[k] for k in best(0, len(ordered))]
    assert all(eligible(x).isdisjoint(eligible(y)) for x, y in itertools.combinations(selected, 2))
    return selected


def paths(chart):
    size = 2 * len(chart) + 1
    outgoing = [[] for _ in range(size)]
    for u, z in enumerate(chart):
        h, t = 2 * u + 1, 2 * u + 2
        outgoing[t].append((z, u))
        outgoing[z].append((h, u))
    assert sum(map(len, outgoing)) == size - 1
    result = {}
    for initial in range(size):
        stack = [(initial, ())]
        seen = set()
        while stack:
            s, sequence = stack.pop()
            assert s not in seen
            seen.add(s)
            result[initial, s] = sequence
            stack.extend((next_slot, (*sequence, u)) for next_slot, u in outgoing[s])
    return result


def verdict(chart, word, routes):
    size = 2 * len(chart) + 1
    state = list(range(size))
    labels, changes = [], []
    perms = []
    for u, z in enumerate(chart):
        h, t = 2 * u + 1, 2 * u + 2
        p = list(range(size))
        p[z], p[t], p[h] = t, h, z
        perms.append(p)
    for u in word:
        labels.append(state[2 * u + 1])
        change = {state[t] for t in range(size) if perms[u][t] != t}
        changes.append(change)
        state = [state[t] for t in perms[u]]
    for a, b in intervals(labels):
        card = labels[a]
        route = routes[2 * word[a] + 2, 2 * word[b] + 1]
        using = tuple(word[j] for j in range(a + 1, b) if card in changes[j])
        assert using == route
        assert any(word[j] == word[a] or word[j] == word[b] for j in range(a + 1, b))
        true_arcs = set(intervals(word[a:b + 1], a))
        assert true_arcs.intersection(eligible((a, b)))
    return len(intervals(labels))


def controls():
    traces = returns = 0
    for first, second in itertools.product(range(3), range(5)):
        for leaf in range(7):
            chart = (0, first, second, leaf)
            route = paths(chart)
            for word in itertools.product(range(4), repeat=5):
                returns += verdict(chart, word, route)
                traces += 1
    generator = random.Random(993100)
    trials = 500
    for _ in range(trials):
        row = [generator.randrange(5) for _ in range(12)]
        spans = intervals(row)
        def compatible(q):
            return all(not crossing(a, b) for a, b in itertools.combinations(q, 2))
        best = max(k for k in range(len(spans) + 1)
                   if any(compatible(q) for q in itertools.combinations(spans, k)))
        assert len(pack(spans)) == best
    return dict(physical_traces=traces, returns=returns, packing_controls=trials)


if __name__ == "__main__":
    rows = json.loads(CORPUS.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    examples = {name: (body, 3, len(body)) for name, body in rows.items()}
    examples |= {"E2_first_repeat": (rows["E2"], 41, 71),
                 "E2_second_repeat": (rows["E2"], 76, 106)}
    result = {"controls": controls(), "cases": {},
              "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in (CORPUS, Path(__file__), HERE / "PLAN.md")}}
    for label, (row, a, b) in examples.items():
        runs = intervals(row[a:b], a)
        selected = pack(runs)
        result["cases"][label] = {"scope": [a, b], "cipher_returns": len(runs),
                                  "minimum_repeat_arcs": len(selected), "certificate": selected,
                                  "max_distinct_inputs": b - a - len(selected)}
        print(label, len(runs), len(selected), b - a - len(selected), flush=True)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
