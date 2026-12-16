import hashlib
import itertools
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAYERS = ROOT / "experiments/keyed_digit_quotient/result.json"
Q = 83


def components(edges):
    groups = [{c} for c in range(Q)]
    owner = list(groups)
    for a, b in edges:
        old, join = owner[a], owner[b]
        if old is join:
            continue
        owners = old | join
        for q in owners:
            owner[q] = owners
    return sorted({tuple(sorted(group)) for group in owner}, key=lambda row: (-len(row), row))


def capacity(axis):
    members = Counter()
    for n in range(Q):
        digits = (n // 25, n // 5 % 5, n % 5)
        members[digits[:axis] + digits[axis + 1:]] += 1
    return {size: size * count for size, count in Counter(members.values()).items()}


def allocate(sizes, bins):
    @lru_cache(maxsize=None)
    def search(at, remaining):
        if at == len(sizes):
            return not any(remaining)
        n = sizes[at]
        for cell, rest in enumerate(remaining):
            if n <= rest:
                nxt = (*remaining[:cell], rest - n, *remaining[cell + 1:])
                if search(at + 1, tuple(sorted(nxt, reverse=True))):
                    return True
        return False
    return search(0, tuple(sorted(bins, reverse=True)))


def edge_sets(full, spans, trim):
    result = []
    for p, i, q, j, n in spans:
        left = full[p][i + trim:i + n]
        right = full[q][j + trim:j + n]
        result.append({tuple(sorted((a, b))) for a, b in zip(left, right, strict=True) if a != b})
    return result


def scan(parts, axis):
    capacities = list(capacity(axis).values())
    tested = []
    for count in range(1, len(parts) + 1):
        for pick in itertools.combinations(range(len(parts)), count):
            edges = set().union(*(parts[i] for i in pick))
            shape = tuple(map(len, components(edges)))
            tested.append([pick, shape, allocate(shape, capacities)])
    excluded = [r for r in tested if not r[-1]]
    minimum = min((len(r[0]) for r in excluded), default=None)
    all_edges = set().union(*parts)
    no_one = []
    for edge in sorted(all_edges):
        shape = tuple(map(len, components(all_edges - {edge})))
        if allocate(shape, capacities):
            no_one.append([edge, shape])
    full = components(all_edges)
    return {
        "bucket_size_type_capacities": capacity(axis),
        "components": full,
        "excluded_subsets": len(excluded),
        "minimum_map_count": minimum,
        "minimal_exclusions": [r[:2] for r in excluded if len(r[0]) == minimum],
        "all_edges": len(all_edges), "one_edge_removals_that_restore_capacity": no_one,
        "all_maps_pass": allocate(tuple(map(len, full)), capacities),
    }


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    prior = LAYERS.read_bytes()
    context = json.loads(prior)
    assert context["corpus_sha256"] == sha(raw)
    spans = context["spans"]
    for axis, maps, grouping, status in context["controls"]:
        planted = {tuple(sorted((int(a), b))) for table in maps for a, b in table.items() if int(a) != b}
        lengths = tuple(map(len, components(planted)))
        assert status and allocate(lengths, list(capacity(axis).values()))
        role = {c: len(block) for block in grouping for c in block}
        assert all(role[a] == role[b] for a, b in planted)
    results = {}
    for trim in (0, 1):
        edges = edge_sets(full, spans, trim)
        results[trim] = [scan(edges, axis) for axis in range(3)]
        print(trim, [(x["minimum_map_count"], len(x["minimal_exclusions"]),
                      len(x["one_edge_removals_that_restore_capacity"])) for x in results[trim]],
              "small components", results[trim][2]["components"][1:], flush=True)
    data = {"corpus_sha256": sha(raw), "prior_sha256": sha(prior), 
            "code_sha256": sha(Path(__file__).read_bytes()), "spans": spans,
            "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True,
            "results": results}
    (HERE / "size_orbits.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
