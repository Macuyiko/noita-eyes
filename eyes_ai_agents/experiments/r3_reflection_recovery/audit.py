import hashlib
import itertools
import json
import math
from collections import deque
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def literal(outputs, deck, key):
    s, v, width = key
    recovered = []
    rotation = [(j + s) % N for j in range(N)]
    reflection = [(v - j) % N for j in range(N)]
    for row in outputs:
        current = deck[:]
        words = []
        for c in row:
            h = current.index(c)
            if h >= width:
                break
            words.append(h)
            current = [current[i] for i in (rotation if h else reflection)]
        recovered.append(words)
    return recovered


def permitted(plant):
    s, v, width = plant["key"]
    possible = [set(range(N)) for _ in range(N)]
    for rows, inputs in zip(plant["rows"], plant["inputs"], strict=True):
        indices = list(range(N))
        for c, i in zip(rows, inputs, strict=True):
            if i:
                possible[c].intersection_update(indices[1:width])
                indices = [indices[(j+s) % N] for j in range(N)]
            else:
                possible[c].intersection_update(indices[:1])
                indices = [indices[(v-j) % N] for j in range(N)]
    return possible


def reachable(graph, root):
    seen = {root}
    pending = [root]
    for n in pending:
        unseen = graph[n] - seen
        pending.extend(unseen)
        seen |= unseen
    return seen


def components(graph):
    undone = set(range(N))
    while undone:
        a = min(undone)
        part = {b for b in reachable(graph, a) if a in reachable(graph, b)}
        yield sorted(part)
        undone -= part


def count_inside(graph, part):
    idx = {a: i for i, a in enumerate(part)}
    masks = [sum(1 << idx[b] for b in graph[a] if b in idx) for a in part]
    masks.sort(key=int.bit_count)

    @lru_cache(None)
    def fill(used):
        i = used.bit_count()
        if i == len(part):
            return 1
        allowed = masks[i] & ~used
        total = 0
        while allowed:
            bit = allowed & -allowed
            allowed ^= bit
            total += fill(used | bit)
        return total

    if len(part) > 20:
        return None
    return fill(0)


def alternative(graph, groups, deck):
    part = next((set(g) for g in groups if len(g) > 1), None)
    if part is None:
        return None
    a = min(part)
    b = min(graph[a] & (part - {a}))
    todo = deque([b])
    predecessor = {b: None}
    while a not in predecessor:
        n = todo.popleft()
        for c in (graph[n] & part) - predecessor.keys():
            predecessor[c] = n
            todo.append(c)
    cycle = [a]
    while predecessor[cycle[-1]] is not None:
        cycle.append(predecessor[cycle[-1]])
    cycle.reverse()
    other = deck[:]
    for left, right in zip(cycle, cycle[1:] + cycle[:1], strict=True):
        other[deck.index(right)] = left
    assert set(other) == set(deck) and other != deck
    return other


def equality_change(expected, candidate):
    forward, inverse = {}, {}
    for p, (a, b) in enumerate(zip(expected, candidate, strict=True)):
        for depth, (x, y) in enumerate(zip(a, b, strict=True)):
            old = forward.setdefault(x, (y, p, depth + 1))
            rev = inverse.setdefault(y, (x, p, depth + 1))
            if old[0] != y:
                return [[old[1], old[2]], [p, depth + 1]]
            if rev[0] != x:
                return [[rev[1], rev[2]], [p, depth + 1]]
    return None


def ambiguity(plant):
    root = plant["root"]
    assert literal(plant["rows"], root, plant["key"]) == plant["inputs"]
    domains = permitted(plant)
    graph = [{root[i] for i in allowed} for allowed in domains]
    assert all(a in d for a, d in enumerate(graph))
    groups = list(components(graph))
    mults = [count_inside(graph, part) for part in groups]
    ambiguity = dict(component_sizes=sorted(map(len, groups)),
                     exact_count=None if None in mults else math.prod(mults),
                     count_lower_bound=math.prod(2 if count is None else count for count in mults))
    other = alternative(graph, groups, root)
    if other:
        text = literal(plant["rows"], other, plant["key"])
        assert [list(map(bool, r)) for r in text] == [list(map(bool, r)) for r in plant["inputs"]]
        ambiguity.update(other_deck=other, other_inputs=text, equality_change=equality_change(plant["inputs"], text))
    return ambiguity


def arithmetic(key):
    s, v, width = key
    checked = 0
    for b in range(N):
        for sign in (-1, 1):
            row = [(b+sign*h) % N for h in range(N)]
            for h in range(width):
                step = s if h else v
                slope = sign if h else -sign
                actual = [row[(j+s) % N if h else (v-j) % N] for j in range(N)]
                predicted = [(b + sign*step + slope*j) % N for j in range(N)]
                assert actual == predicted
                assert row[h] not in actual[:width]
                checked += 1
    return checked


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    target = [r[1:] for r in json.loads(raw)["full"].values()]
    payload = (HERE / "result.json").read_bytes()
    result = json.loads(payload)
    assert sha(raw) == result["corpus_sha256"] and sum(map(len, target)) == 1027
    assert sha((HERE / "run.py").read_bytes()) == result["source_sha256"]
    prior = HERE.parent / "r3_reflection_distances" / "result.json"
    assert sha(prior.read_bytes()) == result["prior_sha256"]
    plants = result["plants"]
    def shared_prefix(a, b):
        return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))

    panel_pairs = list(itertools.combinations(range(len(target)), 2))
    topology = [shared_prefix(target[i], target[j]) for i, j in panel_pairs]
    for plant in plants:
        assert [shared_prefix(plant["rows"][i], plant["rows"][j]) for i, j in panel_pairs] == topology
    for case in result["outcomes"]:
        log = (HERE / (case["tag"] + ".log")).read_bytes()
        assert sha(log) == case["log_sha256"]
        assert (b"Starting search at" in log) == case["search_started"]
        tag = case["tag"]
        rows = (target if tag.startswith("target") else
                plants[0 if tag == "prefix_control" else int(tag[-1])]["rows"])
        if "deck" in case:
            expected = literal(rows, case["deck"], case["key"])
            assert expected == case["decoded"]
            assert all(len(r) >= n for r, n in zip(expected, case["train_sizes"], strict=True))
            assert case["full_replay"] == all(len(r) == len(t) for r, t in zip(expected, rows, strict=True))
            if "true_deck" in case:
                p = plants[int(tag[-1])]
                assert case["true_deck"] == (case["deck"] == p["root"])
                assert case["true_inputs"] == (expected == p["inputs"])
    resolved = []
    for p in plants:
        impact = ambiguity(p)
        resolved.append(impact)
        print(p["key"], impact["exact_count"], impact["count_lower_bound"],
              impact.get("equality_change"), flush=True)
    out = dict(status="PASS", result_sha256=sha(payload), source_sha256=sha(Path(__file__).read_bytes()),
               checked_transitions=sum(arithmetic(p["key"]) for p in plants), ambiguity=resolved,
               equality_coordinates="engine-order zero-based panel index, raw zero-based header-inclusive position")
    (HERE / "audit.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
