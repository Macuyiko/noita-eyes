import hashlib
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "experiments/keyed_digit_buckets/size_orbits.json"
BRIDGE = ROOT / "experiments/last_eye_bucket_crossings/result.json"


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def occupancy(n, cap=25):
    # Pick the counts of size-5 through size-1 buckets, independently
    # of which possible two-eye values have those occupancies.
    def visit(k, left, room):
        if k == 1:
            if 0 <= left <= room:
                yield (left,)
            return
        low = max(0, left - room * (k - 1))
        for count in range(low, min(room, left // k) + 1):
            for tail in visit(k - 1, left - k * count, room - count):
                yield (*tail, count)
    yield from visit(5, n, cap)


def canonical(n, axis):
    buckets = Counter()
    for c in range(n):
        ds = (c // 25, c // 5 % 5, c % 5)
        buckets[ds[:axis] + ds[axis + 1:]] += 1
    counts = Counter(buckets.values())
    return tuple(counts[i] for i in range(1, 6))


def fits(shape, population):
    sizes = tuple((i + 1) * value for i, value in enumerate(population))
    @lru_cache(maxsize=None)
    def allocate(i, residual):
        if i == len(shape):
            # Unseen labels are unconstrained and fill the remainder.
            return True
        weight = shape[i]
        return any(allocate(i + 1, residual[:j] + (room - weight,) + residual[j + 1:])
                   for j, room in enumerate(residual) if room >= weight)
    return allocate(0, sizes)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(raw)
    assert sum(map(len, data["full"].values())) == 1036
    base_raw, bridge_raw = (path.read_bytes() for path in (BASE, BRIDGE))
    base, bridge = map(json.loads, (base_raw, bridge_raw))
    assert base["corpus_sha256"] == bridge["corpus_sha256"] == sha(raw)
    reports = {}
    for label, trim in (("full", 0), ("trim", 1)):
        maps = []
        for p, i, q, j, n in base["spans"]:
            maps.append(list(zip(data["full"][p][i + trim:i + n], data["full"][q][j + trim:j + n])))
        p, i, q, j, n, _ = bridge["target"]["deranged"]["any"][1][0]
        maps.append(list(zip(data["full"][p][i + trim:i + n], data["full"][q][j + trim:j + n])))
        components = [{c} for c in range(83)]
        for pattern in maps:
            for a, b in pattern:
                if components[a] != components[b]:
                    joined = components[a] | components[b]
                    for c in joined:
                        components[c] = joined
        shape = tuple(sorted(map(len, {frozenset(comp) for comp in components}), reverse=True))
        assert shape == ((82, 1) if trim == 0 else (80, 2, 1))
        rows = []
        for n in range(83, 126):
            arbitrary = [v for v in occupancy(n) if fits(shape, v)]
            packed = [fits(shape, canonical(n, axis)) for axis in range(3)]
            rows.append({"degree": n, "arbitrary_capacity_patterns": arbitrary, "packed": packed})
        least = next(entry for entry in rows if entry["arbitrary_capacity_patterns"])
        packed_min = [next(entry["degree"] for entry in rows if entry["packed"][axis]) for axis in range(3)]
        exact83 = [v for v in occupancy(83, 83) if fits(shape, v)]
        reports[label] = {"components": shape, "degrees": rows, "first_arbitrary": least,
                          "first_packed": packed_min, "minimum_buckets_if_83": min(map(sum, exact83))}
        print(label, shape, "arbitrary", least, "packed", packed_min, flush=True)
    receipt = {"corpus_sha256": sha(raw), "base_sha256": sha(base_raw), "bridge_sha256": sha(bridge_raw),
               "source_sha256": sha(Path(__file__).read_bytes()), "coordinates": "zero-based, header-inclusive, half-open",
               "prior_exposure": True, "cases": reports}
    (HERE / "capacity.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
