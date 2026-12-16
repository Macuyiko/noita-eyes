import itertools
import json
from collections import defaultdict
from pathlib import Path

from local import HERE, MOD, SOURCE, digest, policies


def expand(types, k):
    seen = set()
    for t in types:
        members = set()
        for a, b in itertools.permutations(t, 2):
            # Directly solve b'=(b-a)*m=1 over the finite wheel.
            multiplier = next(m for m in range(1, MOD) if (b-a)*m % MOD == 1)
            members.add(tuple(sorted((x-a)*multiplier % MOD for x in t)))
        assert t == min(members) and not seen.intersection(members)
        seen.update(members)
    assert seen == {(0, 1, *v) for v in itertools.combinations(range(2, MOD), k-2)}
    return len(seen)


def main():
    previous = HERE / "local.json"
    record = json.loads(previous.read_bytes())
    assert record["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    results = {}
    for name, tied in policies().items():
        if not name.startswith("joint_") or "_full_" not in name:
            continue
        groups = {frozenset(rows[p][i] for p, i in g) for g in tied}
        neighbors = defaultdict(set)
        for g in groups:
            for x in g:
                neighbors[x] |= g - {x}
        x = max(neighbors, key=lambda y: (len(neighbors[y]), -y))
        if len(neighbors[x]) > 12:
            result = dict(kind="degree", eye=x, neighbors=sorted(neighbors[x]))
        else:
            assert len(neighbors[x]) == 12
            sat = [g for g in groups if len(g) == 4 and x in g]
            a, b = next((a, b) for a, b in itertools.combinations(sat, 2) if len(a & b) > 1)
            result = dict(kind="saturation", eye=x, neighbors=sorted(neighbors[x]),
                          groups=[sorted(a), sorted(b)])
        results[name] = result
    # In the first main-window case there were only ball rejects or
    # local fits, so combine the reported retained types with the
    # normalized orbit universe recovered by direct orbit assignment.
    sizes = {}
    for k in (4, 5):
        remaining = {(0, 1, *v) for v in itertools.combinations(range(2, MOD), k-2)}
        types = []
        while remaining:
            a = min(remaining)
            # a is the smallest remaining member of its entire orbit.
            orbit = {tuple(sorted((x-i)*pow((j-i) % MOD, -1, MOD) % MOD for x in a))
                     for i, j in itertools.permutations(a, 2)}
            types.append(a)
            remaining.difference_update(orbit)
        assert all(sum(x["counts"].values()) == len(types)
                   for x in record["results"] if x["offsets"] == k)
        sizes[k] = dict(types=len(types), normalized=expand(types, k))
    out = dict(hashes={p.name: digest(p) for p in
                      (SOURCE, previous, Path(__file__), HERE / "ORBIT_AUDIT_PLAN.md")},
               coordinates="zero-based header-inclusive tied destinations",
               cases=results, orbits=sizes)
    (HERE / "orbit_audit.json").write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")
    print(sizes, [(n, r["kind"], r["eye"], len(r["neighbors"])) for n, r in results.items()])


if __name__ == "__main__":
    main()
