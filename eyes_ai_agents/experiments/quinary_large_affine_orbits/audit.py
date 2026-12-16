import hashlib
import itertools
import json
from collections import Counter, defaultdict, deque
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GRID = set(itertools.product(range(5), repeat=3))
POINTS = range(83)


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def flat_inventory(flat_size, orbit, n_flats, pair_degree):
    missing = 125 - orbit
    options = {
        i: [n for n in range(n_flats + 1) if (flat_size - i) * n % orbit == 0]
        for i in range(1, flat_size + 1)
    }
    answers = []

    def count(parts, flats, points, pairs):
        i = len(parts) + 1
        if i > flat_size:
            if points == pairs == 0 and flat_size * flats % orbit == 0:
                answers.append([flats, *parts])
            return
        for n in options[i]:
            if n > flats or i * n > points or comb(i, 2) * n > pairs:
                break
            count([*parts, n], flats - n, points - i * n, pairs - comb(i, 2) * n)

    count([], n_flats, missing * 31, comb(missing, 2) * pair_degree)
    return sorted(answers)


def component(graph, seed):
    pending = deque([seed])
    seen = {seed}
    while pending:
        for v in graph[pending.popleft()] - seen:
            pending.append(v)
            seen.add(v)
    return seen


def check_clique(maps, case):
    label_graph = defaultdict(set)
    for f in maps:
        for a, b in f.items():
            label_graph[a].add(b)
            label_graph[b].add(a)
    focus = set(case["component"])
    assert component(label_graph, min(focus)) == focus
    clique = case["clique"]
    if clique is None:
        return 0
    assert len(set(clique)) == case["colors"] + 1 and set(clique) <= focus
    pair_graph = defaultdict(set)
    for f in maps:
        for a, b in itertools.combinations(sorted(f.keys() & focus), 2):
            u, v = (a, b), tuple(sorted((f[a], f[b])))
            pair_graph[u].add(v)
            pair_graph[v].add(u)
    assert [row[:2] for row in case["overflow"]] == [
        list(edge) for edge in itertools.combinations(clique, 2)
    ]
    for a, b, proof in case["overflow"]:
        assert len(set(proof)) > case["cap"] and set(proof) <= focus
        equalities = {(a, b)}
        while True:
            common = defaultdict(set)
            for edge in set(equalities):
                for u, v in component(pair_graph, edge):
                    common[u].add(v)
                    common[v].add(u)
            classes = []
            unseen = set(focus)
            while unseen:
                group = component(common, min(unseen))
                classes.append(group)
                unseen -= group
            if any(set(proof) <= group for group in classes):
                break
            new = {pair for group in classes for pair in itertools.combinations(sorted(group), 2)}
            assert equalities < new
            equalities = new
    return len(case["overflow"])


def controls():
    directions = {v for v in GRID - {(0, 0, 0)} if next(x for x in v if x) == 1}
    planes = [{p for p in GRID if sum(a * b for a, b in zip(v, p)) % 5 == t}
              for v in directions for t in range(5)]
    lines = {frozenset(tuple((a + t * b) % 5 for a, b in zip(p, v)) for t in range(5))
             for p in GRID for v in directions}
    assert len(planes) == 155 and len(lines) == 775
    results = {}
    for name, q, similarity, reflection in (
        ("elliptic", lambda x, y: x*x - 2*y*y,
         lambda x, y, z: (2*x + 2*y, x + 2*y, 2*z), lambda x, y, z: (-x, y, z)),
        ("hyperbolic", lambda x, y: x*y,
         lambda x, y, z: (2*x, y, 2*z), lambda x, y, z: (y, x, z)),
    ):
        missing = {(x, y, q(x, y) % 5) for x, y in itertools.product(range(5), repeat=2)}
        def shift(u, v):
            return lambda x, y, z: (x + u, y + v, z + q(x + u, y + v) - q(x, y))
        actions = [shift(1, 0), shift(0, 1), similarity, reflection]
        results[name] = dict(inventory=Counter(len(p & missing) for p in planes),
                             orbit=check_action(missing, actions))
        stable = lambda p: tuple(v % 5 for v in reflection(*p))
        assert sum(stable(p) == p for p in GRID) == 25
        assert all(stable(stable(p)) == p for p in GRID)
    missing = {(0, 0, z) for z in range(5)}
    actions = [lambda x, y, z: (x + y, y, z), lambda x, y, z: (y, x, z),
               lambda x, y, z: (2*x, y, z), lambda x, y, z: (x, y, z + 1)]
    results["line"] = dict(inventory=Counter(len(p & missing) for p in lines),
                           orbit=check_action(missing, actions))
    missing = {(x, y, 0) for x, y in itertools.product(range(5), repeat=2)}
    actions = [lambda x, y, z: (x + 1, y, z), lambda x, y, z: (x, y + 1, z),
               lambda x, y, z: (x, y, 2*z)]
    results["plane"] = dict(inventory=Counter(len(p & missing) for p in planes),
                            orbit=check_action(missing, actions))
    return results


def check_action(missing, actions):
    graph = defaultdict(set)
    for f in actions:
        table = {p: tuple(x % 5 for x in f(*p)) for p in GRID}
        assert set(table.values()) == GRID and {table[p] for p in missing} == missing
        origin = table[0, 0, 0]
        images = [table[p] for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        for p, image in table.items():
            predicted = tuple((origin[i] + sum(p[j] * (images[j][i] - origin[i])
                                                for j in range(3))) % 5 for i in range(3))
            assert predicted == image
            if p not in missing:
                graph[p].add(image)
                graph[image].add(p)
    assert component(graph, min(GRID - missing)) == GRID - missing
    return len(graph)


def full_stutter_bounds(inventories):
    results = []
    for inventory in inventories:
        sections = {i for i, n in enumerate(inventory) if n}
        if 25 in sections:
            continue
        largest = max(sections)
        smallest = min(sections)
        for order in (4, 5):
            for i in sorted(sections):
                cycles, rem = divmod(25 - i, order)
                if rem:
                    continue
                assert cycles >= 2
                if 2 * order > largest:
                    results.append([largest, order, i, cycles, "two parallel lines"])
                    continue
                assert order == 4 and largest < 3 * order
                empty_lines = 30 - 6 * cycles + comb(cycles, 2)
                required = smallest * empty_lines
                possible = i * (6 - (cycles + 1) // 2)
                assert required > possible
                results.append([largest, order, i, cycles, required, possible])
    return results


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    prior = HERE.parent / "large_eye_orbits"
    payload = (HERE / "result.json").read_bytes()
    result = json.loads(payload)
    assert sha(raw) == result["corpus_sha256"]
    assert sha((prior / "run.py").read_bytes()) == result["helper_sha256"]
    frozen = (prior / "result.json").read_bytes()
    assert sha(frozen) == result["prior_sha256"]
    assert json.loads(frozen)["spans"] == result["spans"]
    assert sha((HERE / "run.py").read_bytes()) == result["source_sha256"]
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    tables = []
    for trim in (0, 1):
        maps = []
        for p, a, q, b, n in result["spans"]:
            pairs = set(zip(rows[p][a+trim:a+n], rows[q][b+trim:b+n], strict=True))
            assert len(dict(pairs)) == len({y for _, y in pairs}) == len(pairs)
            maps.append(dict(pairs))
        assert sum(x == y for x, y in maps[4].items()) == 10
        assert maps[4][26] == 20 and maps[4][65] == 54
        assert (maps[4].get(51) == 26) == (trim == 0)
        tables.append(maps)
    checks = [check_clique([tables[c["trim"]][i] for i in c["indices"]], c) for c in result["cases"]]
    assert checks == [10, 0, 21, 10, 0, 21]
    plane_counts = flat_inventory(25, 100, 155, 6)
    line_counts = flat_inventory(5, 120, 775, 1)
    assert plane_counts == sorted(result["planes100"])
    assert line_counts == result["lines120"] == [[624, 150, 0, 0, 0, 1]]
    plants = controls()
    assert all([record["inventory"].get(i, 0) for i in range(26)] in plane_counts
               for name, record in plants.items() if name != "line")
    assert len({tuple(sorted(record["inventory"].items())) for name, record in plants.items()
                if name != "line"}) == 3
    assert [plants["line"]["inventory"].get(i, 0) for i in range(6)] == line_counts[0]
    audit = dict(status="PASS", result_sha256=sha(payload), source_sha256=sha(Path(__file__).read_bytes()),
                 checked_clique_edges=sum(checks), controls=plants,
                 full_stutter_bounds=full_stutter_bounds(plane_counts))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print("PASS", checks, audit["full_stutter_bounds"])


if __name__ == "__main__":
    main()
