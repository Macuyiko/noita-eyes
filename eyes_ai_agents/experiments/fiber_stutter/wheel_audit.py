import itertools
import json

from forecast import HERE, SOURCE, sha


def reachable(maps):
    n = 83
    relation = {(x, x) for x in range(n)}
    stutter = maps[-1]
    relation.update(stutter.items())
    relation.update((y, x) for x, y in stutter.items())
    ops = [op for m in maps for op in (m, {y: x for x, y in m.items()})]
    while True:
        old = len(relation)
        for m in ops:
            relation.update({(m[x], m[y]) for x, y in relation if x in m and y in m})
        for v in range(n):
            neighbors = [x for x in range(n) if (x, v) in relation]
            relation.update(itertools.product(neighbors, repeat=2))
        if len(relation) == old:
            return sorted({tuple(x for x in range(n) if (x, y) in relation)
                           for y in range(n)}, key=lambda g: (-len(g), g))


def main():
    wheel_path = HERE / "wheel.json"
    r = json.loads(wheel_path.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    maps = [dict(zip(rows[a][s:s+n], rows[b][t:t+n], strict=True))
            for a, s, b, t, n in r["windows"]]
    assert maps == [{int(k): v for k, v in m.items()} for m in r["maps"]]
    labels = [x for x, y in maps[-1].items() if x == y]
    fixed = {step: sum((step - x) % 28 == x for x in range(28)) for step in range(28)}
    assert len(labels) > 3 * max(fixed.values())
    largest = reachable(maps)[0]
    assert list(largest) == r["translation"]["largest_group"]
    assert len(largest) > 3
    cases = {str(indices): len(reachable([maps[i] for i in (*indices, 3)])[0])
             for size in range(4) for indices in itertools.combinations(range(3), size)}
    out = dict(wheel_sha256=sha(wheel_path), audit_sha256=sha(HERE / "wheel_audit.py"),
               fixed_labels=labels, reflection_fixed_group_counts=fixed,
               largest_forced_group_by_long_map_indices=cases)
    (HERE / "wheel_audit.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
