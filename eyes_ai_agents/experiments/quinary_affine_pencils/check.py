import itertools
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORBIT = HERE.parent / "quinary_large_affine_orbits"
SOURCE = HERE.parent / "large_eye_orbits" / "run.py"
CORE = (0, 1, 2, 4)


def partition_proof(helper, maps, ids, trim, fixed_only):
    actions = [maps[i] for i in ids]
    visible = helper["focus"](actions, range(83))
    components, _ = helper["pair_components"](actions, visible)
    lookup = {edge: i for i, group in enumerate(components) for edge in group}
    helper["expand"].__globals__["CAP"] = 4
    fixed = {a for a, b in maps[4].items() if a == b}
    assert len(fixed) == 10 and fixed <= set(visible)
    candidates = set(itertools.combinations(sorted(fixed), 2)) if fixed_only else set()
    motion = {(20, 26), (54, 65)}
    assert maps[4][26] == 20 and maps[4][65] == 54
    seed_ids = {lookup[e] for e in candidates | motion}
    overflow = {i: helper["expand"](visible, components, lookup, i) for i in seed_ids}
    graph = {x: set() for x in fixed}
    for a, b in candidates:
        if overflow[lookup[a, b]]:
            graph[a].add(b)
            graph[b].add(a)
    clique = helper["find_clique"](graph, 6) if fixed_only else None
    found = dict(trim=trim, indices=ids, component=visible, cap=4, colors=5, clique=clique,
                 overflow=[[a, b, overflow[lookup[a, b]]] for a, b in
                           itertools.combinations(clique or [], 2)],
                 moving=[[a, b, overflow[lookup[a, b]]] for a, b in sorted(motion)])
    return found


def grid_check(audit, planes100):
    grid = audit["GRID"]
    directions = {p for p in grid - {(0, 0, 0)} if next(x for x in p if x) == 1}
    dot = lambda p, q: sum(x * y for x, y in zip(p, q)) % 5
    pencils = {u: {v for v in directions if dot(u, v) == 0} for u in directions}
    assert len(pencils) == 31 and all(len(pencil) == 6 for pencil in pencils.values())
    assert all(sum({v, w} <= pencil for pencil in pencils.values()) == 1
               for v, w in itertools.combinations(directions, 2))
    for v in directions:
        partitions = {frozenset(tuple((a + t*b) % 5 for a, b in zip(p, v)) for t in range(5))
                      for p in grid}
        assert len(partitions) == 25
        for line in partitions:
            p = next(iter(line))
            hits = [sum(dot(q, u) == dot(p, u) for u in pencils[v]) for q in grid]
            assert all(h == (6 if q in line else 1) for q, h in zip(grid, hits))

    for small, exceptional, regular in ((5, 1, 6), (5, 9, 4)):
        allowed = {counts for counts in itertools.product((small, exceptional, regular), repeat=5)
                   if sum(counts) == 25}
        assert {tuple(sorted(a)) for a in allowed} == {
            (5,)*5, tuple(sorted((exceptional, *([regular]*4))))
        }
        match = [r for r in planes100 if tuple(i for i, n in enumerate(r) if n)
                 == tuple(sorted((small, exceptional, regular)))]
        assert len(match) == 1 and match[0][exceptional] == 25
        allowed_nonuniform = {
            k for k in range(7) if any((30 + (regular - 5)*k + (exceptional - regular)*h - 25) % 5 == 0
                                      for h in range(k + 1))
        }
        assert allowed_nonuniform == {0, 5}

    # Two actual graphs supply both pencil inventories with nontrivial quotient actions.
    checks = []
    for q in (lambda x, y: x*x - 2*y*y, lambda x, y: x*y):
        missing = {(x, y, q(x, y) % 5) for x, y in itertools.product(range(5), repeat=2)}
        uniform = {v for v in directions
                   if all(sum(dot(p, v) == i for p in missing) == 5 for i in range(5))}
        assert uniform == pencils[0, 0, 1]
        reflect = (lambda x, y, z: (-x % 5, y, z)) if q(1, 0) else (lambda x, y, z: (y, x, z))
        assert {reflect(*p) for p in missing} == missing
        assert sum(reflect(x, y, 0)[:2] == (x, y)
                   for x, y in itertools.product(range(5), repeat=2)) == 5
        checks.append(len(uniform))
    return checks


def main():
    helper = runpy.run_path(str(SOURCE))
    audit = runpy.run_path(str(ORBIT / "audit.py"))
    sha = audit["sha"]
    raw = (ROOT / "data/corpus.json").read_bytes()
    previous = (ORBIT / "result.json").read_bytes()
    record = json.loads(previous)
    assert record["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    checks = []
    for trim in (0, 1):
        maps = [helper["map_from"](rows, w, trim) for w in record["spans"][:8]]
        for ids, fixed_only in ((CORE, False), (tuple(range(8)), True)):
            proof = partition_proof(helper, maps, ids, trim, fixed_only)
            assert all(group for _, _, group in proof["moving"])
            actions = [maps[i] for i in ids]
            assert audit["check_clique"](actions, proof) == (15 if fixed_only else 0)
            for a, b, group in proof["moving"]:
                edge_case = dict(proof, clique=[a, b], colors=1, overflow=[[a, b, group]])
                assert audit["check_clique"](actions, edge_case) == 1
            checks.append(proof)
            print(trim, ids, proof["clique"], [len(g) for _, _, g in proof["moving"]])
        assert len(checks[-1]["component"]) == 80
    control_counts = grid_check(audit, record["planes100"])
    output = dict(status="PASS", corpus_sha256=sha(raw), prior_sha256=sha(previous),
                  helper_sha256=sha(SOURCE.read_bytes()),
                  verifier_sha256=sha((ORBIT / "audit.py").read_bytes()),
                  source_sha256=sha(Path(__file__).read_bytes()),
                  coordinates=record["coordinates"], prior_exposure=True,
                  spans=record["spans"][:8], cases=checks, graph_control_pencils=control_counts)
    (HERE / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
