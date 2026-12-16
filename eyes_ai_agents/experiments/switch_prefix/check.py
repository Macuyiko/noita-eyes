import hashlib
from itertools import combinations
import json
from pathlib import Path

from run import ROOT, HERE, setup, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/switch_prefix/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
full = {n: corpus["full"][n] for n in corpus["names"]}
rows = {n: row[1:] for n, row in full.items()}
groups = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
candidates = load("experiments/previous_eye_gate/result.json")["cases"]
branches = load("experiments/double_swap_switch/result.json")["cases"]
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
size = 83 * len(states)

for branch, result in zip(branches, report["cases"], strict=True):
    case = candidates[branch["index"]]

    def gate(card):
        return int(bool(case["mask"] & (1 << (card // case["place"] % 5))))

    parent = roots_from([(a, b, None) for a, b in result["links"]], len(states))
    expected = 0
    representatives = set()
    for a, b in combinations(full, 2):
        same = gate(full[a][0]) == gate(full[b][0])
        for t, (x, y) in enumerate(zip(rows[a], rows[b]), 1):
            same = same and x == y
            linked = parent(states[a, t]) == parent(states[b, t])
            assert linked == same
            if same:
                representatives.update((states[a, t], states[b, t]))
    expected = len(representatives) - len({parent(s) for s in representatives})
    assert len(result["links"]) == expected
    assert result["status"] == "OPEN"
    root = roots_from(result["closure"]["trace"], size + 2)
    for a, b in result["links"]:
        assert all(root(83 * a + c) == root(83 * b + c) for c in range(83))
    _, _, hidden, reads = setup(rows, groups, case, branch["reverse"])
    fixed = {root(node) for node in reads[:-2]}
    switch = [root(size), root(size + 1)]
    assert len(set(switch)) == 2 and not fixed.intersection(switch)
    assert len(set(map(root, hidden))) == 2
    assert not set(map(root, hidden)).intersection(fixed | set(switch))
    offset = gate(full["E4"][case["cover"][0] - 1])
    for n, row in rows.items():
        for t in range(1, len(row)):
            card = row[t - 1]
            read_slots = fixed | {switch[bit ^ offset ^ gate(card)] for bit in case["partition"]}
            assert root(83 * states[n, t] + card) not in read_slots
print("PASS: pairwise prefix equivalence and no forced adjacent repeats")
