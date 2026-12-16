from collections import defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/buffer_switch_bound/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
policies = load("experiments/xgak_policy_closure/result.json")["policies"]
partitions = {}
for n, row in rows.items():
    hits = defaultdict(list)
    for t, card in enumerate(row[1:], start=1):
        hits[card].append(t)
    arcs = [(a + 1, b) for times in hits.values() for a, b in zip(times, times[1:])]
    assert all(a < b for a, b in arcs)
    partitions[n] = []
    for initial in set(range(83)) - {row[1]}:
        links = arcs + ([(1, hits[initial][0])] if hits[initial] else [])
        previous = {b: a for a, b in links}
        assert len(previous) == len(links)
        heads = {}
        for t in range(1, len(row)):
            heads[t] = heads[previous[t]] if t in previous else t
        partitions[n].append(heads)

for policy in policies:
    groups = policy["groups"]
    result = report["policies"][policy["name"]]
    expected = {}
    for i, group in enumerate(groups):
        for n in rows:
            times = {t + 1 for panel, t in group if panel == n}
            if all(len({heads[t] for t in times}) > 1 for heads in partitions[n]):
                expected[str(i)] = n
                break
    assert result["mandatory"] == expected
    for n in rows:
        times = {t + 1 for i in expected for panel, t in groups[int(i)] if panel == n}
        counts = [len({heads[t] for t in times}) for heads in partitions[n]]
        assert min(counts) == result["bounds"][n]
    assert result["bounds"]["E2"] == 35
print("PASS: independent slot-path replay for all three policies")
