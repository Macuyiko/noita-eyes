import hashlib
import itertools
import json
import runpy
from collections import defaultdict
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
METHOD = runpy.run_path(str(HERE / "distance.py"))
BASE = METHOD["BASE"]


@lru_cache(maxsize=100_000)
def exact_small(edges):
    if not edges:
        return 0
    return 1 + min(exact_small(tuple(e for e in edges if label not in e)) for label in edges[0])


def compact_bound(edges, axis):
    buckets = defaultdict(set)
    for c in range(83):
        buckets[METHOD["bucket"](c, axis)].add(c)
    buckets = list(buckets.values())
    owner = {c: k for k, group in enumerate(buckets) for c in group}
    projected = [(edge, frozenset(owner[c] for c in edge)) for edge in edges]
    base = {i: exact_small(tuple(edge for edge, where in projected if where == {i}))
            for i in range(len(buckets))}
    options = []
    for count in (2, 3, 4):
        for ids in itertools.combinations(range(len(buckets)), count):
            selected = frozenset(ids)
            sizes = sum(len(buckets[i]) for i in ids)
            if sizes > 16:
                continue
            clauses = tuple(edge for edge, lands in projected if lands <= selected)
            claim = exact_small(clauses)
            gain = claim - sum(base[i] for i in ids)
            if gain:
                options.append((gain, ids, clauses, claim))
    unallocated = set(range(len(buckets)))
    groups = []
    for _, ids, clauses, claim in sorted(options, key=lambda item: (-item[0], len(item[1]), item[1])):
        if set(ids) <= unallocated:
            unallocated.difference_update(ids)
            groups.append([sorted(set().union(*(buckets[i] for i in ids))), clauses, claim])
    for i in sorted(unallocated):
        if base[i]:
            groups.append([sorted(buckets[i]), tuple(edge for edge, where in projected if where == {i}), base[i]])
    return groups


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(raw)
    reductions = (HERE / "reduction.json").read_bytes()
    reduced = json.loads(reductions)
    results = []
    for row in reduced["results"]:
        axis, trim = row["axis"], row["trim"]
        maps = BASE["actions"](data["full"], trim)
        clauses = METHOD["conflicts"](maps, BASE["pair_orbits"](maps), row["excluded"], axis)
        parts = compact_bound(clauses, axis)
        bound = sum(part[-1] for part in parts)
        results.append({"axis": axis, "trim": trim, "certificates": parts, "lower_bound": bound})
        print(axis, trim, bound, flush=True)
    payload = {"corpus_sha256": BASE["sha"](raw), "source_sha256": BASE["sha"](Path(__file__).read_bytes()),
               "conflicts_source_sha256": BASE["sha"]((HERE / "distance.py").read_bytes()),
               "reduction_sha256": BASE["sha"](reductions), "prior_exposure": True,
               "coordinates": "zero-based, header-inclusive, half-open", "results": results}
    (HERE / "packing_bound.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
