import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

from run import HERE, SOURCE, WINDOWS, digest

PATH_CAP = 250000
PACK_CAP = 250000


def paths(maps, duplicated):
    adjacency = defaultdict(set)
    for index, edges in enumerate(maps):
        for x, y in edges:
            if x == y or x in duplicated or y in duplicated:
                continue
            adjacency[x].add((y, index + 1))
            adjacency[y].add((x, -index - 1))
    found = {}
    visited = 0

    def visit(nodes, moves, counts, mask):
        nonlocal visited
        if visited >= PATH_CAP:
            return
        visited += 1
        if moves and nodes[0] < nodes[-1] and not any(counts):
            found.setdefault(mask, (nodes, moves))
            return
        if len(moves) == 8:
            return
        for nxt, move in sorted(adjacency[nodes[-1]]):
            if mask >> nxt & 1:
                continue
            k = abs(move) - 1
            counts[k] += 1 if move > 0 else -1
            visit(nodes + [nxt], moves + [move], counts, mask | 1 << nxt)
            counts[k] -= 1 if move > 0 else -1

    for root in sorted(adjacency):
        visit([root], [], [0] * len(maps), 1 << root)
    return found, visited


def pack(found):
    masks = sorted(found, key=lambda m: (m.bit_count(), m))
    minimal = []
    for m in masks:
        if not any(old & m == old for old in minimal):
            minimal.append(m)
    best = []
    branches = 0

    def visit(options, chosen):
        nonlocal best, branches
        if branches >= PACK_CAP:
            return
        branches += 1
        if len(chosen) > len(best):
            best = chosen
        union = 0
        for m in options:
            union |= m
        if not options or len(chosen) + union.bit_count() // options[0].bit_count() <= len(best):
            return
        first, *rest = options
        visit([m for m in rest if not (m & first)], chosen + [first])
        visit(rest, chosen)

    visit(minimal, [])
    return [found[m] for m in best], branches


def hitting(found):
    supports = list(found)

    def members(mask):
        return [1 << x for x in range(83) if mask >> x & 1]

    remaining = supports
    best = []
    while remaining:
        choices = set(bit for m in remaining for bit in members(m))
        bit = max(choices, key=lambda b: (sum(bool(b & m) for m in remaining), -b))
        best.append(bit)
        remaining = [m for m in remaining if not m & bit]
    branches = 0

    def visit(options, chosen):
        nonlocal best, branches
        if branches >= PACK_CAP:
            return
        branches += 1
        if not options:
            if len(chosen) < len(best):
                best = chosen
            return
        if len(chosen) + 1 >= len(best):
            return
        pivot = min(options, key=lambda m: (m.bit_count(), m))
        for bit in members(pivot):
            visit([m for m in options if not (m & bit)], chosen + [bit])

    visit(supports, [])
    assert all(any(m & bit for bit in best) for m in supports)
    return dict(complete=branches < PACK_CAP, branches=branches,
                cover=[bit.bit_length() - 1 for bit in best])

def replay(maps, duplicated, certificates):
    used = set(duplicated)
    for nodes, moves in certificates:
        assert len(nodes) == len(set(nodes)) == len(moves) + 1
        assert not used.intersection(nodes)
        used.update(nodes)
        for x, y, move in zip(nodes, nodes[1:], moves):
            a, b = (x, y) if move > 0 else (y, x)
            assert (a, b) in maps[abs(move) - 1]
        assert all(moves.count(k) == moves.count(-k) for k in range(1, len(maps) + 1))


def controls():
    rng = random.Random(58401)
    projection = list(range(83)) + list(range(13))
    rng.shuffle(projection)
    offsets = rng.sample(range(1, 96), 4)
    synthetic = [{(projection[x], projection[(x + k) % 96])
                  for x in rng.sample(range(96), width)}
                 for k, width in zip(offsets, (32, 33, 34, 17))]
    positive, seen = paths(synthetic, set(range(13)))
    assert not positive
    bad = [{(0, 1), (3, 2)}, {(1, 2), (4, 3)}]
    impossible, _ = paths(bad, set())
    chosen, _ = pack(impossible)
    assert len(chosen) == 1
    replay(bad, set(), chosen)
    return dict(additive_offsets=offsets, additive_partial_paths=seen, negative=chosen)


def main():
    original = HERE / "result.json"
    prior = json.loads(original.read_bytes())
    assert prior["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = []
    for a, s, b, t, n in WINDOWS:
        edges = set(zip(rows[a][s:s+n], rows[b][t:t+n], strict=True))
        maps.append(edges)
    result = {}
    for trim in (0, 1):
        old = next(r for r in prior["results"] if r["cases"] == [f"windows_{trim}"])
        duplicated = {int(x) for x in old["by_eye"]}
        if trim == 0:
            assert rows["E1"][29:33] == rows["W1"][29:33] == [81, 21, 19, 0]
            duplicated.add(81)
        for label, selected in (("long", maps[:3]), ("joint", maps)):
            found, seen = paths(selected, duplicated)
            chosen, branches = pack(found)
            replay(selected, duplicated, chosen)
            hit = hitting(found)
            extra = len(hit["cover"]) if hit["complete"] else len(chosen)
            result[f"{trim}_{label}"] = dict(duplicated=sorted(duplicated),
                partial_paths=seen, supports=len(found), pack_branches=branches,
                certificates=chosen, hitting_set=hit, lower_bound=83 + len(duplicated) + extra)
    out = dict(hashes={p.name: digest(p) for p in
               (SOURCE, original, Path(__file__), HERE / "run.py", HERE / "COUNTER_PLAN.md")},
               windows=WINDOWS, coordinates="zero-based header-inclusive starts plus length",
               controls=controls(), results=result)
    (HERE / "counter.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

