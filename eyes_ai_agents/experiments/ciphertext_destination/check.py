from collections import Counter, deque
import json
from pathlib import Path

here = Path(__file__).resolve().parent
report = json.loads((here / "result.json").read_bytes())


def path(eq, a, b):
    pred = {a: None}
    queue = deque([a])
    while queue and b not in pred:
        x = queue.popleft()
        for u, v in eq:
            y = v if u == x else u if v == x else None
            if y is not None and y not in pred:
                pred[y] = x
                queue.append(y)
    if b not in pred:
        return None
    result = [b]
    while result[-1] != a:
        result.append(pred[result[-1]])
    return result[::-1]


def certificate(case):
    return min((p for a, b in case["unequal"]
                if (p := path(case["equal"], a, b)) is not None), key=len)


print(Counter(tuple(certificate(case)) for case in report["cases"]))
print("P4_data", certificate(report["repairs"]["P4_data"]))

root = here.parents[1]
def load(path):
    return json.loads((root / path).read_bytes())

import hashlib
from itertools import combinations

for file, digest in report["hashes"].items():
    assert hashlib.sha256((root / file).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = [(n, t) for n in corpus["names"] for t in range(1, len(rows[n]) + 1)]
offset = {state: 83 * i for i, state in enumerate(states)}


def audit(trace, claimed):
    edges = {}
    for a, b, _ in trace:
        edges.setdefault(a, []).append(b)
        edges.setdefault(b, []).append(a)
    components = {}
    for start in edges:
        pending = [start]
        while pending:
            item = pending.pop()
            if item not in components:
                components[item] = start
                pending.extend(edges[item])
    cards = {}
    for n, t in states:
        if t < len(rows[n]):
            c = rows[n][t]
            post = offset[n, t + 1] + c
            cards.setdefault(components.get(post, post), set()).add(c)
    same = {pair for group in cards.values() for pair in combinations(sorted(group), 2)}
    opposite = set()
    for start in offset.values():
        labels = [min(cards[r]) for i in range(start, start + 83)
                  if (r := components.get(i, i)) in cards]
        opposite.update(tuple(sorted(pair)) for pair in combinations(labels, 2))
    assert same == set(map(tuple, claimed["equal"]))
    assert opposite == set(map(tuple, claimed["unequal"]))
    if not claimed["arbitrary"]:
        assert certificate(claimed)

frozen = load("experiments/previous_eye_global/result.json")["cases"]
for initial, claimed in zip(frozen, report["cases"], strict=True):
    audit(initial["trace"], claimed)
repairs = load("experiments/common_destination/result.json")["policies"]
for name, claimed in report["repairs"].items():
    audit(repairs[name]["control"]["trace"], claimed)
print("PASS: independent raw-card equalities and inequalities")
