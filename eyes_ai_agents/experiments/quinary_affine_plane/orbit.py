import hashlib
import itertools
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/large_eye_orbits/result.json"
HELPER = PRIOR.with_name("audit.py")
BASE = runpy.run_path(str(HELPER))
SOLVER = runpy.run_path(str(PRIOR.with_name("run.py")))
ORDER = 125 * 124 * 120 * 100


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inventories(size):
    ranges = [[n for n in range(32) if n * (6 - i) % size == 0] for i in range(7)]
    missing = 31 - size
    return [line for line in itertools.product(*ranges)
            if sum(line) == 31
            and sum(i * n for i, n in enumerate(line)) == 6 * missing
            and sum(i * (i - 1) // 2 * n for i, n in enumerate(line)) == missing * (missing - 1) // 2]


def overflow(component, orbits, locations, seed):
    members = [{c: {c} for c in component} for _ in range(2)]
    pending = [seed]
    seen = {seed}
    while pending:
        for axis, a, b in orbits[pending.pop()]:
            left, right = members[axis][a], members[axis][b]
            if left is right:
                continue
            merged = left | right
            if len(merged) > 20:
                return sorted(merged)
            for x, y in itertools.product(left, right):
                index = locations.get((axis, min(x, y), max(x, y)))
                if index is not None and index not in seen:
                    seen.add(index)
                    pending.append(index)
            for x in merged:
                members[axis][x] = merged
    return None


def test(maps, component, moves):
    within = set(component)
    reduced = [{a: b for a, b in f.items() if a in within} for f in maps]
    locations, orbits = BASE["relations"](reduced, moves)
    failed = {i: block for i in range(len(orbits))
              if len(orbits[i]) > 1 and (block := overflow(component, orbits, locations, i))}
    neighbors = [{c: set() for c in component} for _ in range(2)]
    for index in failed:
        for d, x, y in orbits[index]:
            neighbors[d][x].add(y)
            neighbors[d][y].add(x)
    for axis in range(2):
        clique = SOLVER["find_clique"](neighbors[axis], 5)
        if clique:
            witnesses = [[x, y, failed[locations[axis, x, y]]] for x, y in itertools.combinations(clique, 2)]
            return {"axis": axis, "clique": clique, "overflows": witnesses}
    return None


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(corpus)["full"]
    assert sum(map(len, full.values())) == 1036
    prior = PRIOR.read_bytes()
    raw = json.loads(prior)
    assert raw["corpus_sha256"] == sha(corpus)
    points = list(itertools.product(range(1, 5), range(1, 5), range(5)))
    index = {p: i for i, p in enumerate(points)}
    moves = ((0, 1),) * 3 + ((1, 0),)
    transforms = (lambda x, y, z: (2 * x % 5, y, z),
                  lambda x, y, z: (x, 2 * y % 5, z),
                  lambda x, y, z: (x, y, (z + x) % 5),
                  lambda x, y, z: (y, x, z))
    plant = [{i: index[f(*p)] for i, p in enumerate(points)} for f in transforms]
    assert len(BASE["largest"](plant)) == 80
    assert test(plant, list(range(80)), moves) is None
    reports = {}
    for trim in (0, 1):
        maps = [SOLVER["map_from"](full, spec, trim) for spec in raw["spans"][:8]]
        component = BASE["largest"](maps)
        assert len(component) == 80
        cases = []
        for axes in itertools.product(((0, 1), (1, 0)), repeat=len(maps)):
            cases.append([axes, test(maps, component, axes)])
        reports[trim] = {"component": component, "cases": cases}
        print(trim, len(cases), sum(v is not None for _, v in cases), flush=True)
    available = [n for n in range(80, 126) if ORDER % n == 0]
    assert inventories(20) == [(0, 4, 25, 0, 0, 0, 2)]
    assert inventories(24) == [(0, 24, 6, 0, 0, 0, 1)]
    record = {"corpus_sha256": sha(corpus), "prior_sha256": sha(prior),
              "source_sha256": sha(Path(__file__).read_bytes()), "helper_sha256": sha(HELPER.read_bytes()),
              "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True,
              "candidate_orbit_orders": available, "projective20": inventories(20),
              "projective24": inventories(24), "positive_control": "80-cell transitive with plane swap",
              "results": reports}
    (HERE / "orbit.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
