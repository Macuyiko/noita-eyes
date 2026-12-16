import itertools
import json
from collections import defaultdict
from pathlib import Path

from reflect import extend
from run import HERE, SOURCE, WINDOWS, digest


def diagnostic(maps, removed, signs):
    adj = defaultdict(list)
    for j, edges in enumerate(maps, 1):
        for x, y in sorted(edges):
            if not ({x, y} & removed):
                adj[x].append((y, j))
                adj[y].append((x, -j))
    values = {}
    parts = []
    equations = [set(), set()]
    for root in sorted(adj):
        if root in values:
            continue
        values[root] = (0, [0]*4, [0]*4)
        todo = [root]
        parts.append([])
        while todo:
            x = todo.pop()
            parts[-1].append(x)
            bit, fixed, flipped = values[x]
            for y, move in adj[x]:
                nb, nf = extend(bit, flipped, move, signs)
                _, nc = extend(0, fixed, move, (0, 0, 0, 0))
                if y not in values:
                    values[y] = (nb, nc, nf)
                    todo.append(y)
                    continue
                ob, oc, of = values[y]
                if nb != ob:
                    return dict(status="parity")
                for eq, a, b in zip(equations, (nc, nf), (oc, of), strict=True):
                    row = tuple((u-v) % 7 for u, v in zip(a, b))
                    if any(row):
                        eq.add(row)
    pairs = []
    for component in parts:
        for x, y in itertools.combinations(component, 2):
            if values[x][0] == values[y][0]:
                pairs.append((x, y))

    def dot(a, b):
        return sum(x*y for x, y in zip(a, b)) % 7

    masks = []
    counts = []
    for axis, eq in enumerate(equations, 1):
        masks.append({})
        for key in itertools.product(range(7), repeat=4):
            if any(dot(key, row) for row in eq):
                continue
            coords = {x: dot(key, v[axis]) for x, v in values.items()}
            mask = sum(1 << i for i, (x, y) in enumerate(pairs) if coords[x] == coords[y])
            masks[-1].setdefault(mask, key)
        counts.append(len(masks[-1]))
    for a, x in masks[0].items():
        for b, y in masks[1].items():
            if not a & b:
                return dict(status="survives", mask_counts=counts, coordinate_moves=[x, y])
    return dict(status="collision", mask_counts=counts)


def plant():
    shifts = [(1, 0, 1), (0, 1, 2), (1, 2, 3), (0, 2, 1)]
    states = list(itertools.product(range(2), range(7), range(7)))
    locations = {v:i for i, v in enumerate(states)}
    maps = [{(i, locations[(b ^ flip, (x + dx) % 7,
                            ((-y if flip else y) + dy) % 7)])
             for i, (b, x, y) in enumerate(states)}
            for flip, dx, dy in shifts]
    assert diagnostic(maps, set(), (1, 0, 1, 0))["status"] == "survives"
    assert diagnostic([{(0, 1), (2, 1)}, set(), set(), set()],
                      set(), (0, 0, 0, 0))["status"] == "collision"
    return shifts


def main():
    source = HERE / "order98.json"
    old = json.loads(source.read_bytes())
    assert old["hashes"]["corpus.json"] == digest(SOURCE)
    original = json.loads((HERE / "extra.json").read_bytes())
    duplicate = set(original["results"]["0"]["duplicated"])
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = [set(zip(rows[a][i:i+n], rows[b][j:j+n], strict=True))
            for a, i, b, j, n in WINDOWS]
    results = []
    for row in old["survivors"]:
        extra = row["extra"]
        for signs, order in row["lifts"]:
            if order is None or order % 49 == 0:
                results.append(dict(extra=extra, signs=signs,
                                    **diagnostic(maps, duplicate.union(extra), signs)))
    survivors = [r for r in results if r["status"] == "survives"]
    record = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, source, HERE / "extra.json", HERE / "EXTRA_PLAN.md",
                           HERE / "reflect.py", Path(__file__))},
                  plant=plant(), checked=len(results), survivors=survivors, results=results)
    (HERE / "mixed98.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("checked", len(results), "survivors", len(survivors), survivors[:10])


if __name__ == "__main__":
    main()
