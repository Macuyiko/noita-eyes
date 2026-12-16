import hashlib
import json
from pathlib import Path

from run import ROOT, HERE, setup, classify, close, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/double_swap_support/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
groups = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
candidates = load("experiments/previous_eye_gate/result.json")["cases"]
frozen = load("experiments/double_swap_switch/result.json")["cases"]
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
size = 83 * len(states)


def audit_deductions(trace, named, occurrences):
    root = roots_from(trace, size + 2)
    slots = [root(x) for x in named]
    witnesses = {slot: set() for slot in slots}
    layouts = [set(root(base + c) for c in range(83)) for base in range(0, size, 83)]
    for deck in layouts:
        for slot in set(slots).intersection(deck):
            witnesses[slot].update(deck - {slot})
    stationary = set.intersection(*witnesses.values())
    implied = set()
    unchanged = set()
    for step, reverse in occurrences:
        permutation = (3, 2, 1, 0) if reverse else (2, 3, 0, 1)
        for t, u in ((step, step + 1), (step + 1, step)):
            for card in range(83):
                old, new = root(83 * t + card), root(83 * u + card)
                if old in slots:
                    required = slots[permutation[slots.index(old)]]
                elif old in stationary:
                    required = old
                else:
                    continue
                if new != required:
                    pair = tuple(sorted((83 * u + card, required)))
                    implied.add(pair)
                    if old in stationary:
                        unchanged.add(pair)
    return implied, unchanged


stationary_links = 0
for branch, result in zip(frozen, report["cases"], strict=True):
    candidate = candidates[branch["index"]]
    pairing = branch["reverse"]
    merged, anchors, hidden, reads = setup(rows, groups, candidate, pairing)
    occurrences = [(states[tuple(c)], i if pairing else 0)
                   for i, group in enumerate(merged[-1 - pairing:]) for c in group]
    named = [size, size + 1, *hidden]
    current = branch["closure"]
    for links in result["added"]:
        implied, unchanged = audit_deductions(current["trace"], named, occurrences)
        assert implied == set(map(tuple, links))
        stationary_links += len(unchanged)
        anchors.extend(links)
        if links is not result["added"][-1]:
            current = close(rows, merged, 83, anchors, [])
    final = result["closure"]
    assert classify(final, hidden, reads, size + 2) == result["status"]
    if result["status"] == "OPEN":
        assert not audit_deductions(final["trace"], named, occurrences)[0]
        root = roots_from(final["trace"], size + 2)
        assert all(root(a) == root(b) for a, b in anchors)
print("PASS: independent swap and stationarity deductions, final support fixed points")

print('Off-support links across all cases', stationary_links)
