import itertools
import json
import runpy
from collections import Counter
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORBIT = HERE.parent / "quinary_large_affine_orbits"
PRIOR = HERE.parent / "quinary_affine_plane"
HELPER = HERE.parent / "large_eye_orbits" / "run.py"


def pack(inventory):
    sizes = [i for i, n in enumerate(inventory) if n]
    signatures = [p for p in itertools.combinations_with_replacement(sizes, 5) if sum(p) == 45]
    vectors = [tuple(p.count(s) for s in sizes) for p in signatures]

    @lru_cache(None)
    def solve(i, remaining):
        if i == len(vectors):
            return [()] if not any(remaining) else []
        v = vectors[i]
        maximum = min(n // k for n, k in zip(remaining, v) if k)
        return [(take, *tail) for take in range(maximum + 1)
                for tail in solve(i + 1, tuple(n - take*k for n, k in zip(remaining, v)))]

    return [tuple((p, n) for p, n in zip(signatures, c) if n)
            for c in solve(0, tuple(inventory[s] for s in sizes))]


def audit_pack(inventory):
    sizes = [i for i, n in enumerate(inventory) if n]
    signatures = {tuple(sorted(p)) for p in itertools.product(sizes, repeat=5) if sum(p) == 45}
    vectors = {p: Counter(p) for p in signatures}

    @lru_cache(None)
    def visit(state):
        if not any(state):
            return {()}
        left = dict(zip(sizes, state))
        usable = [p for p, v in vectors.items() if all(n <= left[s] for s, n in v.items())]
        present = [s for s in sizes if left[s]]
        focusing = min(present, key=lambda s: sum(s in p for p in usable))
        answers = set()
        for p in usable:
            if focusing in p:
                next_state = tuple(left[s] - vectors[p][s] for s in sizes)
                answers.update(tuple(sorted((p, *rest))) for rest in visit(next_state))
        return answers

    return {tuple(sorted(Counter(p).items())) for p in visit(tuple(inventory[s] for s in sizes))}


def plane_control(grid):
    missing = {p for p in grid if 0 in p[:2]}
    dirs = {p for p in grid - {(0, 0, 0)} if next(x for x in p if x) == 1}
    pencils = [
        tuple(sorted(sum(sum(x*y for x, y in zip(p, v)) % 5 == t for p in missing)
                     for t in range(5))) for v in dirs
    ]
    inventory = Counter(i for pencil in pencils for i in pencil)
    assert len(missing) == 45 and inventory[25] == 2
    assert tuple(sorted(Counter(pencils).items())) in pack([inventory[i] for i in range(26)])
    return dict(inventory=sorted(inventory.items()), pencils=sorted(Counter(pencils).items()))


def main():
    orbit = runpy.run_path(str(ORBIT / "run.py"))
    proof = runpy.run_path(str(ORBIT / "audit.py"))
    helper = runpy.run_path(str(HELPER))
    prior_audit = runpy.run_path(str(PRIOR / "audit.py"))
    sha = proof["sha"]
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(raw)["full"]
    reused = (ORBIT / "result.json").read_bytes()
    spans = json.loads(reused)["spans"][:8]
    assert sum(map(len, rows.values())) == 1036 and json.loads(reused)["corpus_sha256"] == sha(raw)
    all_inventories = sorted(orbit["inventories"](25, 80, 155, 6))
    assert all_inventories == proof["flat_inventory"](25, 80, 155, 6)
    assert len(all_inventories) == 17
    plans = []
    for inventory in all_inventories:
        assert inventory[25] <= 2
        if inventory[25]:
            continue
        packings = pack(inventory)
        assert set(packings) == audit_pack(inventory)
        if packings:
            assert all(sum(n for _, n in p) == 31 for p in packings)
            plans.append((inventory, packings))
    assert len(plans) == 2
    assert sorted(len(p) for _, p in plans) == [5, 11]
    for n, packings in plans:
        if n[13]:
            assert all(dict(p).get((5, 10, 10, 10, 10)) == 4 for p in packings)
        else:
            assert n[15] == 8

    cases = []
    old_orbits = (PRIOR / "orbit.json").read_bytes()
    old_certificates = json.loads(old_orbits)
    assert old_certificates["corpus_sha256"] == sha(raw)
    for trim in (0, 1):
        maps = [helper["map_from"](rows, span, trim) for span in spans]
        labels = helper["focus"](maps, range(83))
        assert len(labels) == 80
        for ids, cap, colors in [
            ((0, 1, 2, 4), 25, 4),
            (tuple(range(8)), 20, 4),
            (tuple(range(6)), 10, 8),
        ]:
            actions = [maps[i] for i in ids]
            cert = orbit["certificate"](helper, actions, cap, colors)
            assert proof["check_clique"](actions, cert) == len(cert["overflow"]) == colors*(colors+1)//2
            cases.append(dict(trim=trim, indices=ids, **cert))
            print(trim, cap, colors, cert["clique"])
        two_planes = old_certificates["results"][str(trim)]
        assert two_planes["component"] == labels
        published = two_planes["cases"]
        assert {tuple(map(tuple, moves)) for moves, _ in published} == set(
            itertools.product(((0, 1), (1, 0)), repeat=8))
        for moves, evidence in published:
            assert len(set(evidence["clique"])) == 5 and set(evidence["clique"]) <= set(labels)
            assert prior_audit["certificate"](maps, moves, set(labels), evidence["axis"], evidence["clique"])
    control = plane_control(proof["GRID"])
    sources = (ORBIT / "run.py", ORBIT / "audit.py", PRIOR / "audit.py", HELPER)
    report = dict(status="PASS", corpus_sha256=sha(raw), prior_sha256=sha(reused),
                  two_plane_certificates_sha256=sha(old_orbits),
                  source_sha256=sha(Path(__file__).read_bytes()),
                  dependency_sha256={p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in sources},
                  coordinates="zero-based, header-inclusive, half-open", prior_exposure=True, spans=spans,
                  inventories=all_inventories, nonplanar_packings=plans, cases=cases, control=control)
    (HERE / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
