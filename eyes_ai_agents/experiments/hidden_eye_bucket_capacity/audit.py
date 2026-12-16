import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAVED = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
CROSS = ROOT / "experiments/last_eye_bucket_crossings/result.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def occupancy(shapes, counts):
    # Keep distinct types separate even when they have equal capacity.
    caps = [(size + 1) * count for size, count in enumerate(counts) if count]
    for layout in itertools.product(range(len(caps)), repeat=len(shapes)):
        used = Counter()
        for slot, weight in zip(layout, shapes):
            used[slot] += weight
        if all(used[j] <= bound for j, bound in enumerate(caps)):
            return True
    return False


def degrees(n):
    return [r for r in range(1, 6) if n % r == 0 and n // r <= 25]


def connected(points, dimensions, moves):
    found = {min(points)}
    pending = list(found)
    while pending:
        current = pending.pop()
        for neighbor in moves(current, dimensions):
            assert neighbor in points
            if neighbor not in found:
                found.add(neighbor)
                pending.append(neighbor)
    return len(found)


def regular_slice_certificate():
    candidates = 0
    for height in (4, 5):
        # Each occupied row and column has four points. Summing the
        # row and column totals gives equal counts of active rows
        # and columns. Four active rows leaves no holes; five leaves
        # one hole in each row and column.
        for a in itertools.combinations(range(5), height):
            for b in itertools.combinations(range(5), height):
                holes = ((),) if height == 4 else itertools.permutations(b)
                for missing in holes:
                    matrix = set(itertools.product(a, b)) - set(zip(a, missing))
                    assert set(Counter(p[0] for p in matrix).values()) == {4}
                    assert set(Counter(p[1] for p in matrix).values()) == {4}
                    def adjacency(point, _):
                        return (other for other in matrix if point[0] == other[0] or point[1] == other[1])
                    assert connected(matrix, (), adjacency) == len(matrix)
                    candidates += 1
    assert candidates == 145


def examples():
    points = {(x, y, z) for x, y, z in itertools.product(range(5), repeat=3) if (z - x - y) % 5}
    assert len(points) == 100
    for i in range(3):
        fibers = Counter(p[:i] + p[i + 1:] for p in points)
        assert len(fibers) == 25 and set(fibers.values()) == {4}

    def moves(p, _):
        x, y, z = p
        return [((x + 1) % 5, y, (z + 1) % 5), (x, (y + 1) % 5, (z + 1) % 5),
                (2 * x % 5, 2 * y % 5, 2 * z % 5)]
    assert connected(points, (), moves) == 100

    def rectangular_moves(p, dimensions):
        return [p[:i] + ((p[i] + 1) % n,) + p[i + 1:] for i, n in enumerate(dimensions)]
    for dimensions, volume in (((4, 4, 5), 80), ((4, 5, 5), 100)):
        cuboid = set(itertools.product(*(range(n) for n in dimensions)))
        assert connected(cuboid, dimensions, rectangular_moves) == volume == len(cuboid)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(raw)["full"]
    cap_raw = (HERE / "capacity.json").read_bytes()
    fit_raw = (HERE / "fit84.json").read_bytes()
    cap, trial = map(json.loads, (cap_raw, fit_raw))
    assert cap["corpus_sha256"] == trial["corpus_sha256"] == sha(raw)
    assert cap["source_sha256"] == sha((HERE / "capacity.py").read_bytes())
    assert trial["code_sha256"] == sha((HERE / "fit84.py").read_bytes())
    assert cap["base_sha256"] == trial["size_sha256"] == sha(SAVED.read_bytes())
    assert cap["bridge_sha256"] == trial["bridge_sha256"] == sha(CROSS.read_bytes())
    all_caps = {n: [] for n in range(83, 126)}
    for counts in itertools.combinations_with_replacement(range(6), 25):
        n = sum(counts)
        if n in all_caps:
            all_caps[n].append(tuple(counts.count(k) for k in range(1, 6)))
    for name, t in (("full", 0), ("trim", 1)):
        case = cap["cases"][name]
        specifications = json.loads(SAVED.read_bytes())["spans"]
        best = json.loads(CROSS.read_bytes())["target"]["deranged"]["any"][1][0]
        specifications.append(best[:5])
        edges = [[] for _ in range(83)]
        for p, i, q, j, length in specifications:
            for u, v in zip(rows[p][i + t:i + length], rows[q][j + t:j + length]):
                edges[u].append(v)
                edges[v].append(u)
        shapes = []
        not_seen = set(range(83))
        while not_seen:
            reach = [min(not_seen)]
            count = 0
            while reach:
                c = reach.pop()
                if c in not_seen:
                    not_seen.remove(c)
                    count += 1
                    reach.extend(edges[c])
            shapes.append(count)
        assert sorted(shapes, reverse=True) == case["components"]
        for record in case["degrees"]:
            n = record["degree"]
            assert {s for s in all_caps[n] if occupancy(shapes, s)} == {
                tuple(v) for v in record["arbitrary_capacity_patterns"]}
            for axis in range(3):
                traces = [p for i, p in enumerate(itertools.product(range(5), repeat=3)) if i < n]
                by_type = Counter(Counter(p[:axis] + p[axis + 1:] for p in traces).values())
                sizes = [by_type[k] for k in range(1, 6)]
                assert occupancy(shapes, sizes) == record["packed"][axis]
    assert {n: degrees(n) for n in range(81, 100) if degrees(n)} == {
        84: [4], 85: [5], 88: [4], 90: [5], 92: [4], 95: [5], 96: [4]}
    regular_slice_certificate()
    assert not any(81 <= depth * plane <= 99 for depth in range(1, 6) for plane in (16, 20))
    examples()
    known = trial["synthetic"]["known"]["witness"]
    assert Counter(known) == {i: 4 for i in range(21)}
    for recorded in trial["synthetic"]["maps"]:
        mapping = [(known[int(a)], known[b]) for a, b in recorded.items()]
        assert len(dict(mapping)) == len({a for a, _ in mapping}) == len({b for _, b in mapping})
        assert all(dict(mapping)[a] == b for a, b in mapping)
    result = {"corpus_sha256": sha(raw), "capacity_sha256": sha(cap_raw), "fit_sha256": sha(fit_raw),
              "code_sha256": sha(Path(__file__).read_bytes()), "enumerated_slice_patterns": 145,
              "transitive_examples": [80, 100, 100], "no_transitive_size_in": [81, 100],
              "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS: occupancy census, 145 connected slices, and explicit 80/100 orbits.")


if __name__ == "__main__":
    main()
