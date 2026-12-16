import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "experiments/large_eye_orbits/result.json"
Q = 5
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def scaled_difference(a, b, factor):
    return [(x - factor * y) % Q for x, y in zip(a, b)]


def basis(rows, order=None):
    if not rows:
        return {}
    order = range(len(rows[0])) if order is None else order
    table = {}
    for row in rows:
        cur = list(row)
        for col in order:
            if not cur[col]:
                continue
            if col in table:
                cur = scaled_difference(cur, table[col], cur[col])
                continue
            factor = pow(cur[col], -1, Q)
            table[col] = [x * factor % Q for x in cur]
            break
    return table


def row(terms):
    result = [0] * N
    for label, coefficient in terms:
        result[label] = (result[label] + coefficient) % Q
    return result


def in_domain(rows, domain):
    outside = sorted(set(range(N)) - domain)
    inside = sorted(domain)
    restricted = basis(rows, order=outside + inside)
    return [r for pivot, r in restricted.items() if pivot in domain]


def saturate(initial, maps):
    current = basis(initial)
    trace = [len(current)]
    while True:
        additions = []
        for f in maps:
            domain = set(f)
            for src in in_domain(list(current.values()), domain):
                additions.append(row((dest, src[old]) for old, dest in f.items() if src[old]))
        upgraded = basis([*current.values(), *additions])
        if len(upgraded) == len(current):
            return current, trace
        trace.append(len(upgraded))
        current = upgraded


def representatives(matrix):
    free = sorted(set(range(N)) - set(matrix))
    coords = {}
    for c in free:
        coords[c] = [int(c == d) for d in free]
    for c, equation in sorted(matrix.items(), reverse=True):
        coords[c] = [0] * len(free)
        for j, coefficient in enumerate(equation):
            if coefficient and j != c:
                assert j > c
                coords[c] = scaled_difference(coords[c], coords[j], coefficient)
    return [tuple(coords[c]) for c in range(N)]


def difference(a, b):
    return tuple((x - y) % Q for x, y in zip(a, b))


def fibers(points):
    # Formal affine dependencies hold for every actual coordinate
    # assignment satisfying the propagated equations.
    sites = {}
    for i, p in enumerate(points):
        if p in sites:
            return [sites[p], i], []
        sites[p] = i
    lines = defaultdict(set)
    for i, j in itertools.combinations(range(N), 2):
        a, b = points[i], points[j]
        raw = difference(b, a)
        d = next(k for k, v in enumerate(raw) if v)
        mult = pow(raw[d], -1, Q)
        step = tuple(v * mult % Q for v in raw)
        origin = tuple((x - a[d] * y) % Q for x, y in zip(a, step))
        lines[step, origin].update((i, j))
    return None, sorted(sorted(v) for v in lines.values() if len(v) > 2)


def formal_hull(block, points):
    first = points[min(block)]
    spanning = basis([difference(points[i], first) for i in sorted(block)])
    reachable = set(block)
    for i, p in enumerate(points):
        if i in reachable:
            continue
        displacement = list(difference(p, first))
        for c, line in sorted(spanning.items()):
            if displacement[c]:
                displacement = scaled_difference(displacement, line, displacement[c])
        if not any(displacement):
            reachable.add(i)
    return frozenset(reachable)


def planes(fixed, moved, maps, points):
    def enlarge(block):
        return formal_hull(block, points)
    seen = {enlarge(fixed)}
    trace = [len(seen)]
    while True:
        for P in seen:
            if len(P) > 25:
                return ["overfull_plane", sorted(P)], trace, max(map(len, seen))
            if len(P & fixed) >= 6 and P & moved:
                return ["moved_inside_fixed_plane", sorted(P)], trace, max(map(len, seen))
        add = set()
        for P in seen:
            for f in maps:
                img = frozenset(f[x] for x in P if x in f)
                if len(img) >= 6:
                    add.add(enlarge(img))
        for P, R in itertools.combinations(seen, 2):
            if len(P & R) >= 6:
                add.add(enlarge(P | R))
        if not add - seen:
            return None, trace, max(map(len, seen))
        seen |= add
        trace.append(len(seen))


def build(rows, specs, trim):
    maps = []
    for p, a, q, b, n in specs:
        pairs = list(zip(rows[p][a + trim:a + n], rows[q][b + trim:b + n], strict=True))
        table = dict(pairs)
        assert len(table) == len(set(table.values())) and all(table[l] == r for l, r in pairs)
        maps.append(table)
    return maps


def run_case(transformations, fixed, moved, eigen, ratio, line_ratio, trim):
    if trim:
        initial = [row(((54, 1), (65, -1), (20, -ratio), (26, ratio)))]
    else:
        initial = [row(((20, 1), (26, -(1 + eigen)), (51, eigen))),
                   row(((54, 1), (65, -1), (26, -ratio), (51, ratio)))]
    # Distinct fixed planes of S and G S G^-1 intersect in a line.
    # Both contain 13,47,49, and only S fixes 19 because G^-1(19)=20.
    initial.append(row(((49, 1), (47, -line_ratio), (13, line_ratio - 1))))
    equations, history = saturate(initial, transformations)
    coords = representatives(equations)
    equal, lines = fibers(coords)
    verdict, steps, largest = None, [], None
    if equal:
        verdict = ["chart_collision", equal]
    elif any(len(line) > 5 for line in lines):
        verdict = ["overfull_line", next(line for line in lines if len(line) > 5)]
    else:
        verdict, steps, largest = planes(fixed, moved, transformations, coords)
    return {"eigen": eigen, "ratio": ratio, "line_ratio": line_ratio, "affine_rank_trace": history,
            "plane_count_trace": steps, "largest_plane": largest, "verdict": verdict,
            "formal_lines": lines}


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    assert sum(map(len, full.values())) == 1036
    prior = CORE.read_bytes()
    old = json.loads(prior)
    assert old["corpus_sha256"] == sha(data)
    results = {}
    for trim in (0, 1):
        records = build(full, old["spans"], trim)
        stutter = records[4]
        fixed = frozenset(x for x, y in stutter.items() if x == y)
        moved = {p for x, y in stutter.items() if x != y for p in (x, y)}
        assert len(fixed) == 10 and stutter[65] == 54 and stutter[26] == 20
        assert trim or stutter[51] == 26
        h5 = records[2]
        assert {h5[x] for x in (19, 14, 44)} == {13, 47, 49}
        assert {13, 47, 49, 19} <= fixed and h5[20] == 19 and 20 in moved
        scopes = {}
        for name, ids in (("four", (0, 1, 2, 4)), ("eight", range(8)), ("nine", range(9))):
            base = [records[i] for i in ids]
            moves = base + [{y: x for x, y in f.items()} for f in base]
            tested = [run_case(moves, fixed, moved, eigen, ratio, line_ratio, trim)
                      for eigen in ([None] if trim else [1, 2, 3]) for ratio in range(1, 5)
                      for line_ratio in (2, 3, 4)]
            scopes[name] = tested
            print(trim, name, len(tested), sum(t["verdict"] is not None for t in tested),
                  max(t["affine_rank_trace"][-1] for t in tested), flush=True)
        results[trim] = scopes
    output = {"corpus_sha256": sha(data), "prior_sha256": sha(prior),
              "source_sha256": sha(Path(__file__).read_bytes()), "prior_exposure": True,
              "coordinates": "zero-based, header-inclusive, half-open",
              "spans": old["spans"], "results": results}
    (HERE / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
