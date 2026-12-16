from collections import Counter, defaultdict
import hashlib
from itertools import permutations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def orbit_data(points, radix):
    axes = range(len(points[0]))
    values = range(radix)
    shape = set(points)
    counts = [tuple(sum(p[i] == x for p in points) for x in values) for i in axes]
    permutations_ = list(permutations(values))
    valid = []
    for order in permutations(axes):
        choices = [[p for p in permutations_ if all(counts[j][x] == counts[i][p[x]] for x in values)]
                   for i, j in enumerate(order)]
        for transforms in product(*choices):
            moved = [tuple(transforms[i][point[j]] for i, j in enumerate(order)) for point in points]
            if set(moved) == shape:
                valid.append((order, transforms, moved))
    number = {point: i for i, point in enumerate(points)}
    root = roots_from([(i, number[p], None) for _, _, moved in valid for i, p in enumerate(moved)],
                      len(points))
    parts = defaultdict(list)
    for i in range(len(points)):
        parts[root(i)].append(i)
    return counts, valid, sorted(parts.values(), key=lambda p: (-len(p), p))


def main():
    assert len(orbit_data(list(product(range(2), repeat=2)), 2)[1]) == 8
    assert [len(x) for x in orbit_data([(0, 0), (0, 1), (1, 0)], 2)[2]] == [2, 1]
    files = ["data/corpus.json", "experiments/panel_reset_orbits/result.json",
             "experiments/shared_reset_orbits/result.json"]
    corpus, independent, common = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    assert {c for row in rows.values() for c in row[1:]} == set(range(83))
    points = [(c // 25, c // 5 % 5, c % 5) for c in range(83)]
    counts, valid, parts = orbit_data(points, 5)
    cap = len(parts[0])
    fixed = {n: c["full"] > cap for n, c in independent["fixed"].items()}
    switched = [c["full"] > cap for c in independent["switches"]]
    common_bounds = [len(g[0]) for g in common["fixed"].values()]
    common_bounds += [len(c["separate"][0]) for c in common["switched"]]
    print("stabilizer", len(valid), "orbit sizes", [len(p) for p in parts])
    print("arbitrary resets excluded", fixed, sum(switched), "common", min(common_bounds))
    files += ["experiments/separable_eye_orbits/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, counts=counts,
        transformations=[[a, b] for a, b, _ in valid], orbits=parts,
        independent=dict(fixed=fixed, switched=switched),
        common_excluded=all(x > cap for x in common_bounds))) + "\n")


if __name__ == "__main__":
    main()
