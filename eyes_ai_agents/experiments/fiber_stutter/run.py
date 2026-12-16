import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [
    ("E2", 39, "E2", 74, 32),
    ("E4", 57, "E5", 58, 33),
    ("E4", 68, "W4", 71, 34),
    ("E1", 33, "W1", 33, 17),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def operations(maps):
    return [op for m in maps for op in (m, {y: x for x, y in m.items()})]


def closure(oplist, n, x, y):
    labels = list(range(n))

    def merge(a, b):
        if labels[a] == labels[b]:
            return False
        keep, remove = labels[a], labels[b]
        labels[:] = [keep if label == remove else label for label in labels]
        return True

    merge(x, y)
    changed = True
    while changed:
        changed = False
        for op in oplist:
            representative = {}
            for a, b in op.items():
                previous = representative.setdefault(labels[a], b)
                changed |= merge(previous, b)
    return max(labels.count(label) for label in set(labels))


def independent(oplist, x, y):
    groups = [{x, y}]
    while True:
        for op, group in itertools.product(oplist, groups):
            image = {op[a] for a in group if a in op}
            if len(image) > 1 and not any(image <= g for g in groups):
                touching = [g for g in groups if g & image]
                groups = [g for g in groups if not g & image]
                groups.append(image.union(*touching))
                break
        else:
            return max(map(len, groups))


def bounds(maps, n):
    oplist = operations(maps)
    return {(x, y): closure(oplist, n, x, y)
            for x, y in itertools.combinations(range(n), 2)}


def certificate(table, maps, n, width):
    neighbors = [set() for _ in range(n)]
    for (x, y), capacity in table.items():
        if capacity > width:
            neighbors[x].add(y)
            neighbors[y].add(x)
    order = sorted(range(n), key=lambda x: (-len(neighbors[x]), x))
    best = []
    for seed in order:
        clique = [seed]
        candidates = neighbors[seed].copy()
        for x in order:
            if x in candidates:
                clique.append(x)
                candidates.intersection_update(neighbors[x])
        if len(clique) > len(best):
            best = clique
    oplist = operations(maps)
    minimum = min((independent(oplist, x, y)
                   for x, y in itertools.combinations(best, 2)), default=None)
    assert minimum is None or minimum > width
    return dict(clique=best, minimum_verified_capacity=minimum)


def planted(sizes):
    rng = random.Random(84713)
    cells = rng.sample(range(84), 83)
    inverse = {cell: x for x, cell in enumerate(cells)}
    maps = []
    for size in sizes:
        rows = rng.sample(range(7), 7)
        within = [rng.sample(range(12), 12) for _ in rows]
        action = [12 * rows[cell // 12] + within[cell // 12][cell % 12]
                  for cell in cells]
        edges = [(x, inverse[cell]) for x, cell in enumerate(action) if cell in inverse]
        maps.append(dict(rng.sample(edges, size)))
        assert all(cells[y] == action[x] for x, y in maps[-1].items())
    return maps, cells


def main():
    source = ROOT / "data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    maps = []
    for a, i, b, j, length in WINDOWS:
        edges = list(zip(rows[a][i:i+length], rows[b][j:j+length], strict=True))
        assert len(edges) == length
        m = dict(edges)
        assert len(m) == len(dict((y, x) for x, y in edges))
        assert all(m[x] == y for x, y in edges)
        maps.append(m)

    positive, cells = planted(list(map(len, maps)))
    control = bounds(positive, 83)
    assert all(v <= 12 for (x, y), v in control.items() if cells[x] // 12 == cells[y] // 12)
    positive_clique = certificate(control, positive, 83, 12)
    assert len(positive_clique["clique"]) <= 7
    negative = [{0: 1, 1: 2, 2: 0}]
    negative_clique = certificate(bounds(negative, 4), negative, 4, 2)
    assert len(negative_clique["clique"]) == 3

    results = {}
    for name, policy in (("long", maps[:3]), ("stutter", maps[3:]), ("joint", maps)):
        table = bounds(policy, 83)
        results[name] = {}
        for width in (2, 3, 4, 6, 7, 12, 14, 21, 28, 42):
            cert = certificate(table, policy, 83, width)
            cert["excludes"] = len(cert["clique"]) > 84 // width
            results[name][width] = cert
    record = dict(corpus_sha256=digest(source), code_sha256=digest(Path(__file__)),
                  plan_sha256=digest(HERE / "PLAN.md"),
                  coordinates="zero-based header-inclusive, starts with length",
                  windows=WINDOWS, maps=maps, positive_maps=positive,
                  positive_cells=cells, positive=positive_clique,
                  negative=negative_clique, results=results)
    (HERE / "result.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    for name, cases in results.items():
        print(name, {w: len(c["clique"]) for w, c in cases.items()})


if __name__ == "__main__":
    main()
