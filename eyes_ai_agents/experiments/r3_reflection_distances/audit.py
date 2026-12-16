import gzip
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "r3_affine_trigger"
RING = set(range(83))
DISTANCES = set(range(1, 42))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def windows(rows):
    groups = defaultdict(list)
    for row in rows:
        for lo in range(len(row) - 1):
            for hi in range(lo + 2, min(len(row), lo + 8) + 1):
                sample = row[lo:hi]
                if len(sample) != 2 and sample[0] not in sample[1:]:
                    continue
                order = list(dict.fromkeys(sample))
                groups[tuple(order.index(c) for c in sample)].append(order)
    return sorted(groups.items())


def match(domains):
    used = {}
    for a in sorted(range(len(domains)), key=lambda a: len(domains[a])):
        seen = set()

        def find(c):
            for slot in domains[c] - seen:
                seen.add(slot)
                if slot not in used or find(used[slot]):
                    used[slot] = c
                    return True
            return False

        if not find(a):
            return False
    return True


def possible(shape, s, v, k):
    n = max(shape) + 1
    signatures = {p: set() for p in itertools.combinations(range(n), 2)}
    normal = [(j + s) % 83 for j in range(83)]
    trigger = [(v - j) % 83 for j in range(83)]
    exists = False
    for flags in itertools.product((False, True), repeat=len(shape)-1):
        track = list(range(83))
        domains = [set(RING) for _ in range(n)]
        for label, flag in zip(shape, (*flags, None), strict=True):
            indices = range(k) if flag is None else range(1) if flag else range(1, k)
            domains[label].intersection_update(track[j] for j in indices)
            if not domains[label]:
                break
            if flag is not None:
                track = [track[j] for j in (trigger if flag else normal)]
        else:
            if not match(domains):
                continue
            exists = True
            for (a, b), support in signatures.items():
                if len(support) < 41:
                    support.update(min(abs(i-j), 83-abs(i-j))
                                   for i in domains[a] for j in domains[b] if i != j)
    return signatures if exists else None


def chart_possible(joint):
    a, b = min(joint, key=lambda edge: (len(joint[edge]), edge)) if joint else (0, 1)
    edges = [(a, b, {d for x in support for d in (x, 83-x)})
             for (a, b), support in joint.items() if support != DISTANCES]
    for separation in sorted(joint.get((a, b), DISTANCES)):
        chart = [set(RING) for _ in range(83)]
        chart[a], chart[b] = {0}, {separation}
        while True:
            single = [next(iter(d)) for d in chart if len(d) == 1]
            if len(set(single)) != len(single) or not all(chart):
                break
            old_sizes = [len(p) for p in chart]
            occupied = set(single)
            chart = [d - occupied if len(d) > 1 else d for d in chart]
            for x, y, offsets in edges:
                if chart[y] != RING:
                    chart[x] &= {(q + d) % 83 for q in chart[y] for d in offsets}
                if chart[x] != RING:
                    chart[y] &= {(q + d) % 83 for q in chart[x] for d in offsets}
                if not chart[x] or not chart[y]:
                    break
            if [len(p) for p in chart] == old_sizes:
                return True
    return False


def independent(groups, s, v, k):
    joint = {}
    for shape, uses in groups:
        table = possible(shape, s, v, k)
        if table is None:
            return 0
        for labels in uses:
            for (i, j), support in table.items():
                x, y = sorted((labels[i], labels[j]))
                joint.setdefault((x, y), set(DISTANCES)).intersection_update(support)
                if not joint[x, y]:
                    return 1
    return 3 if chart_possible(joint) else 2


def check_plant(plant):
    s, u, v, k = plant["key"]
    assert u == 82 and k <= min(s, 84-s, v)
    for row, inputs in zip(plant["rows"], plant["inputs"], strict=True):
        slots = {label: i for i, label in enumerate(plant["deck"])}
        for expected, i in zip(row, inputs, strict=True):
            assert slots[expected] == i
            if i:
                slots = {a: (p - s) % 83 for a, p in slots.items()}
            else:
                slots = {a: (v - p) % 83 for a, p in slots.items()}
            assert slots[expected] >= k
    assert independent(windows(plant["rows"]), s, v, k) == 3


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    assert sum(map(len, rows)) == 1036
    read = (HERE / "result.json").read_bytes()
    result = json.loads(read)
    assert result["corpus_sha256"] == sha(raw)
    assert all(sha((HERE / name).read_bytes()) == value for name, value in result["sources"].items())
    for plant in result["plants"]:
        check_plant(plant)
    rng = random.Random(1093)
    summary = {}
    for tag, record in result["results"].items():
        parent = (PRIOR / f"{tag}.txt.gz").read_bytes()
        assert record["parent_sha256"] == sha(parent)
        cells = (r[1:] for r in rows) if tag.startswith("external") else rows
        groups = windows(cells)
        prior = [list(map(int, row.split())) for row in gzip.decompress(parent).splitlines()]
        assert [[s, v, k] for s, u, v, k, _, status in prior if u == 82 and status == 2] == [
            row[:3] for row in record["cases"]
        ]
        strata = defaultdict(list)
        for s, v, k, status in record["cases"]:
            strata[status].append((s, v, k))
        verified = 0
        for status, cases in sorted(strata.items()):
            selected = cases if tag.endswith("37") and status != 3 else rng.sample(cases, min(3, len(cases)))
            for key in selected:
                assert independent(groups, *key) == status, (tag, key, status)
            verified += len(selected)
        summary[tag] = dict(counts=Counter(row[-1] for row in record["cases"]), verified=verified,
                            windows=sum(len(uses) for _, uses in groups), shapes=len(groups),
                            minimum_surviving_width=min(k for _, _, k, status in record["cases"] if status == 3))
        print(tag, summary[tag], flush=True)
    out = dict(status="PASS", result_sha256=sha(read), source_sha256=sha(Path(__file__).read_bytes()),
               verified_plants=len(result["plants"]), results=summary)
    (HERE / "audit.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
