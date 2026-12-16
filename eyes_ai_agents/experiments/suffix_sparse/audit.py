from collections import defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here / "result.json").read_bytes())
for name, digest in saved["hashes"].items():
    assert sha256((root / name).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
windows = json.loads((root / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
allowed = set(saved["shifts"])
assert len(allowed) == 37 and allowed <= set(range(82))


def replay(key, panels):
    orders = [[a for a in range(83) if a != b] for b in range(83)]
    assert len(key) == 83
    assert all(sorted(block) == order for block, order in zip(key, orders))
    codes = {}
    for panel, row in panels.items():
        a, b = 66, 5
        for t in range(3, len(row)):
            slot = key[b].index(row[t])
            shift = (slot - orders[b].index(a)) % 82
            assert shift in allowed
            c = key[b][(orders[b].index(a) + shift) % 82]
            assert c == row[t] and c != b
            codes[panel, t] = shift
            a, b = b, c
    assert len(codes) == 1009
    return codes


def check(codes, gap, trim, panels=rows):
    train, reserve = [], []
    for i, (a, p, b, q, n) in enumerate(windows):
        for d in range(n):
            target = reserve if trim and (i in (1, 2) or d == 0) else train
            target.append(((a, p+d), (b, q+d)))
    for d in range(24):
        offset = d + 2 * (d >= gap)
        target = reserve if trim and d == 0 else train
        target.append((("E2", 45+d), ("E2", 80+d), ("W1", 40+offset), ("W1", 70+offset)))
    assert all(len({codes[cell] for cell in group}) == 1 for group in train)
    graph = defaultdict(list)
    by_output = defaultdict(list)
    for cell in codes:
        panel, t = cell
        a, b, c = panels[panel][t-2:t+1]
        by_output[b, c].append((cell, a - (a > b)))

    def link(a, b, delta):
        graph[a].append((b, delta))
        graph[b].append((a, -delta))

    for group in train:
        for cell in group[1:]:
            link(group[0], cell, 0)
    for group in by_output.values():
        first, origin = group[0]
        for cell, rank in group[1:]:
            link(first, cell, origin-rank)
    signature = {}
    for seed in codes:
        if seed in signature:
            continue
        signature[seed] = (seed, 0)
        queue = deque([seed])
        while queue:
            cell = queue.popleft()
            for other, delta in graph[cell]:
                tag = seed, (signature[cell][1] + delta) % 82
                if other not in signature:
                    signature[other] = tag
                    queue.append(other)
                else:
                    assert signature[other] == tag
    forced = sum(len({signature[cell] for cell in group}) == 1 for group in reserve)

    return {"used_shifts": len(set(codes.values())), "trained_ties": len(train),
            "reserve_hits": sum(len({codes[cell] for cell in group}) == 1 for group in reserve),
            "reserve_total": len(reserve), "algebraically_forced": forced}


check(replay(saved["generator_key"], saved["plant_rows"]), 11, 0, saved["plant_rows"])
check(replay(saved["plant"]["key"], saved["plant_rows"]), 11, 0, saved["plant_rows"])
scores = {}
for policy, candidate in saved["results"].items():
    if "key" not in candidate:
        continue
    key = candidate["key"]
    assert sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest() == candidate["key_sha256"]
    scores[policy] = check(replay(key, rows), *map(int, policy.split("_")))
    print(policy, scores[policy])
(here / "audit.json").write_text(json.dumps(scores, indent=2) + "\n")
