import hashlib
import json
from itertools import combinations
from pathlib import Path

from run import build

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/common_deck_reset/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
policies = {p["name"]: p["groups"] for p in
            load("experiments/xgak_policy_closure/result.json")["policies"]}
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
head = 83 * len(states)

def replay(result, anchors, transitions):
    roots = list(range(head + 2))

    def find(node):
        while roots[node] != node:
            roots[node] = roots[roots[node]]
            node = roots[node]
        return node

    for x, y, (kind, *reason) in result["trace"]:
        if kind == "anchor":
            assert (x, y) == anchors[reason[0]]
        else:
            assert kind == "transport"
            group, u, v = reason
            assert find(u) == find(v) and x - u == y - v and abs(x - u) == 83
            assert (min(x, u) // 83, min(y, v) // 83) in transitions[group]
        a, b = find(x), find(y)
        assert a != b
        roots[a] = b
    assert all(find(a) == find(b) for a, b in anchors)
    if result["status"] == "COLLISION":
        a, b = result["collision"]
        assert a != b and find(a) == find(b)
        assert {a, b} == {head, head + 1} or (max(a, b) < head and a // 83 == b // 83)
        return
    assert result["status"] == "NO_COLLISION" and find(head) != find(head + 1)
    decks = [[find(83 * i + c) for c in range(83)] for i in range(len(states))]
    assert all(len(set(deck)) == 83 for deck in decks)
    for group in transitions:
        for a, b in group:
            for source, destination in [(0, 1), (1, 0)]:
                lookup = dict(zip(decks[b + source], decks[b + destination]))
                assert all(lookup.get(u, v) == v
                           for u, v in zip(decks[a + source], decks[a + destination]))



def check(result, policy, switch=None, destination=None):
    groups, anchors = build(rows, policies[policy], switch, destination)
    reset = {(card, 83 * states[n, 0] + card)
             for n in list(rows)[1:] for card in range(83)}
    assert set(anchors[-len(reset):]) == reset
    transitions = [set(combinations((states[tuple(c)] for c in group), 2))
                   for group in groups]
    replay(result, anchors, transitions)
    if result["status"] == "NO_COLLISION" and destination is not None:
        from experiments.switch_decoder.run import roots_from

        root = roots_from(result["trace"], head + 2)
        reads = set()
        bins = {}
        for n, row in rows.items():
            for t, card in enumerate(row):
                label = (destination >> (card // 25)) & 1
                post = root(83 * states[n, t + 1] + card)
                assert bins.setdefault(label, post) == post
                reads.add(root(83 * states[n, t] + card))
        assert len(set(bins.values())) == len(bins)
        assert not reads.intersection(bins.values())


candidates = load("experiments/previous_eye_gate/result.json")["cases"]
for candidate, result in zip(candidates, report["switched"], strict=True):
    check(result, "full139", switch=candidate)
for policy, result in report["repairs"].items():
    check(result, policy)
for mask, result in report["destinations"].items():
    check(result, "P4", destination=int(mask))
print("PASS: reset anchors, transport traces and final closure")
prefix_report = load("experiments/common_deck_reset/prefix_result.json")
for path, digest in prefix_report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
prefixes = {}
for n, row in rows.items():
    prefix = ()
    for t, card in enumerate(row, 1):
        prefix += (card,)
        prefixes.setdefault(prefix, []).append(states[n, t])
links = [(members[0], other) for members in prefixes.values() for other in members[1:]]
assert len(links) == prefix_report["prefix_state_links"]
extra = [(83 * a + card, 83 * b + card) for a, b in links for card in range(83)]
for key, result in prefix_report["outcomes"].items():
    policy, mask = key.split("/")
    groups, anchors = build(rows, policies[policy], destination=None if mask == "None" else int(mask))
    transitions = [set(combinations((states[tuple(c)] for c in group), 2)) for group in groups]
    replay(result, anchors + extra, transitions)
print("PASS: reversible-prefix anchors and final closure", len(links))
