import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "experiments/keyed_digit_quotient/result.json"


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def components(edges):
    adjacency = [set() for _ in range(83)]
    for (x, y) in edges:
        adjacency[x].add(y)
        adjacency[y].add(x)
    left = set(range(83))
    result = []
    while left:
        group = set()
        queue = [min(left)]
        while queue:
            x = queue.pop()
            if x not in group:
                group.add(x)
                queue.extend(adjacency[x] - group)
        left -= group
        result.append(sorted(group))
    return sorted(result, key=lambda v: (-len(v), v))


def possible(weights, capacity):
    # Independent assignment DP. Each component has one size type;
    # labels must exactly fill the available capacity of every type.
    caps = tuple(capacity.values())
    feasible = {caps}
    for n in weights:
        feasible = {remaining[:i] + (room - n,) + remaining[i + 1:]
                    for remaining in feasible for i, room in enumerate(remaining) if room >= n}
        if not feasible:
            return False
    return (0,) * len(caps) in feasible


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)["full"]
    context = BASE.read_bytes()
    scans = (HERE / "size_orbits.json").read_bytes()
    result = json.loads(scans)
    prior = json.loads(context)
    assert result["corpus_sha256"] == prior["corpus_sha256"] == sha(raw)
    assert result["prior_sha256"] == sha(context)
    assert result["code_sha256"] == sha((HERE / "size_orbits.py").read_bytes())
    assert result["spans"] == prior["spans"]
    checked = {}
    for trim in (0, 1):
        maps = []
        for p, i, q, j, n in result["spans"]:
            left, right = corpus[p][i + trim:i + n], corpus[q][j + trim:j + n]
            f = dict(zip(left, right, strict=True))
            assert len(f) == len(set(f.values())) and all(f[x] == y for x, y in zip(left, right))
            maps.append(f)
        views = [{tuple(sorted((a, b))) for a, b in f.items() if a != b} for f in maps]
        edges = set().union(*views)
        comp = components(edges)
        assert list(map(len, comp)) == [80, 2, 1]
        counts = []
        for axis, claim in enumerate(result["results"][str(trim)]):
            projections = [tuple(int(v) for j, v in enumerate(digits) if j != axis)
                           for digits in ((divmod(c, 25)[0], divmod(c % 25, 5)[0], c % 5) for c in range(83))]
            shape = Counter(Counter(projections).values())
            capacities = {k: size * k for k, size in shape.items()}
            assert capacities == {int(k): v for k, v in claim["bucket_size_type_capacities"].items()}
            assert comp == claim["components"] and len(edges) == claim["all_edges"]
            assert possible(list(map(len, comp)), capacities) == claim["all_maps_pass"]
            pool = []
            for pick in range(1, 256):
                active = [i for i in range(8) if pick & 1 << i]
                partition = components(set().union(*(views[i] for i in active)))
                shape = list(map(len, partition))
                if not possible(shape, capacities):
                    pool.append([active, shape])
            assert len(pool) == claim["excluded_subsets"]
            shortest = min((len(p[0]) for p in pool), default=None)
            assert shortest == claim["minimum_map_count"]
            selected = sorted(p for p in pool if len(p[0]) == shortest)
            assert selected == sorted(claim["minimal_exclusions"])
            fell = []
            for edge in sorted(edges):
                areas = list(map(len, components(edges - {edge})))
                if possible(areas, capacities):
                    fell.append([list(edge), areas])
            assert fell == claim["one_edge_removals_that_restore_capacity"]
            counts.append([axis, len(pool), shortest, len(fell)])
        assert {n for group in comp[1:] for n in group} == {1, 2, 35}
        checked[str(trim)] = counts
        print(trim, counts, flush=True)
    data = {"corpus_sha256": sha(raw), "size_orbits_sha256": sha(scans),
            "code_sha256": sha(Path(__file__).read_bytes()), "audit": checked,
            "forced_three_label_bucket_if_last_drop": [1, 2, 35],
            "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
