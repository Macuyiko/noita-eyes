import hashlib
import json
import random
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = runpy.run_path(str(HERE / "run.py"))
FIELD = 5
SIZE = 83


def encode(p):
    return 25 * p[0] + 5 * p[1] + p[2]


def decode(n):
    return n // 25, (n // 5) % 5, n % 5


def make_model(maps, eigen, anchor, origin, line=None):
    model = cp_model.CpModel()
    points = [[model.new_int_var(0, 4, f"p{label}_{i}") for i in range(3)]
              for label in range(SIZE)]
    ranks = [model.new_int_var(0, 124, f"rank{i}") for i in range(SIZE)]
    for rank, (x, y, z) in zip(ranks, points, strict=True):
        model.add(rank == 25 * x + 5 * y + z)
    model.add_all_different(ranks)
    model.add(ranks[anchor] == 1)
    if eigen == 1:
        model.add(ranks[origin] == 0)

    def modulus(lhs, rhs, limit=4):
        wrap = model.new_int_var(-limit, limit, "")
        model.add(lhs == rhs + FIELD * wrap)

    def multiply(a, b):
        term = model.new_int_var(0, 4, "")
        model.add_allowed_assignments([a, b, term],
                                      [(x, y, x * y % FIELD) for x in range(FIELD) for y in range(FIELD)])
        return term

    matrices = []
    offsets = []
    for table in maps[:3]:
        matrix = [[model.new_int_var(0, 4, f"a{len(matrices)}_{r}_{c}") for c in range(3)] for r in range(3)]
        offset = [model.new_int_var(0, 4, "") for _ in range(3)]
        pos = []
        neg = []
        for dest, columns in ((pos, ((0, 1, 2), (1, 2, 0), (2, 0, 1))),
                              (neg, ((2, 1, 0), (1, 0, 2), (0, 2, 1)))):
            for a, b, c in columns:
                dest.append(multiply(multiply(matrix[0][a], matrix[1][b]), matrix[2][c]))
        det = model.new_int_var(1, 4, "")
        modulus(sum(pos) - sum(neg), det)
        for src, dst in table.items():
            for i in range(3):
                terms = [multiply(w, x) for w, x in zip(matrix[i], points[src], strict=True)]
                modulus(sum(terms) + offset[i], points[dst][i])
        matrices.append(matrix)
        offsets.append(offset)
    for source, target in maps[3].items():
        x, y, z = points[source]
        u, v, w = points[target]
        if source == target:
            model.add(z == 0)
        else:
            model.add(z != 0)
        model.add(v == y)
        if eigen == 1:
            model.add(w == z)
            modulus(x + z, u)
        else:
            model.add(u == x)
            modulus(eigen * z, w)
    if line is not None:
        a, b, c = line
        ratio = model.new_int_var(2, 4, "line_ratio")
        for dim in range(3):
            modulus(points[c][dim] - points[a][dim],
                    multiply(points[b][dim], ratio) - multiply(points[a][dim], ratio))
    return model, ranks, matrices, offsets


def solve(maps, eigen, anchor, origin, budget, line=None, known=None):
    model, ranks, matrices, offsets = make_model(maps, eigen, anchor, origin, line)
    if known is not None:
        for v, actual in zip(ranks, known, strict=True):
            model.add(v == actual)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = budget
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    lines = []
    solver.log_callback = lines.append
    status = solver.solve(model)
    output = {"status": solver.status_name(status), "seconds": solver.wall_time,
              "branches": solver.num_branches, "conflicts": solver.num_conflicts,
              "started": any("Starting search" in l for l in lines),
              "log": "\n".join(lines), "witness": None}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        output["witness"] = {
            "ranks": [solver.value(v) for v in ranks],
            "matrices": [[[solver.value(w) for w in row] for row in A] for A in matrices],
            "offsets": [[solver.value(w) for w in b] for b in offsets],
        }
    return output


def plant(domain_sizes):
    rng = random.Random(108800)
    important = [0, 1, 26, 51]
    points = important + rng.sample(sorted(set(range(125)) - set(important)), SIZE - len(important))
    points = [decode(n) for n in points]
    inverse = {p: i for i, p in enumerate(points)}
    maps = []
    for i, target in enumerate(domain_sizes[:3]):
        chosen = rng.sample(range(3), 3)
        offset = [rng.randrange(5) for _ in range(3)]
        available = {}
        for label, point in enumerate(points):
            x = tuple((point[chosen[d]] + offset[d]) % 5 for d in range(3))
            if x in inverse:
                available[label] = inverse[x]
        maps.append({c: available[c] for c in rng.sample(list(available), target)})
    stutter = {i: i for i in rng.sample([i for i, p in enumerate(points) if p[2] == 0], 9)}
    stutter.update({0: 0, 1: 2, 2: 3})
    return [*maps, stutter], list(map(encode, points))


def s_hash(payload):
    return hashlib.sha256(payload).hexdigest()


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    receipt = (HERE / "result.json").read_bytes()
    record = json.loads(receipt)
    assert record["corpus_sha256"] == s_hash(data)
    full_maps = BASE["build"](full, [record["spans"][i] for i in (0, 1, 2, 4)], 0)
    source, chart = plant(list(map(len, full_maps)))
    known = solve(source, 1, 1, 0, 6, known=chart)
    assert known["witness"] and known["witness"]["ranks"] == chart
    unknown = solve(source, 1, 1, 0, 15)
    print("plant", unknown["status"], unknown["started"], unknown["branches"], flush=True)
    tests = []
    # Budgeted search for a witness in each canonical stutter type.
    for trim in (0, 1):
        maps = BASE["build"](full, [record["spans"][i] for i in (0, 1, 2, 4)], trim)
        for eigen in (range(1, 5) if trim else (1, 2, 3)):
            found = solve(maps, eigen, 26 if trim else 51, 13, 10, line=(13, 47, 49))
            tests.append([trim, eigen, found])
            print(trim, eigen, found["status"], found["started"], found["branches"], flush=True)
    result = {"corpus_sha256": s_hash(data), "closure_sha256": s_hash(receipt),
              "source_sha256": s_hash(Path(__file__).read_bytes()), "coordinates": "zero-based, header-inclusive, half-open",
              "plant": {"maps": source, "chart": chart, "known": known, "blind": unknown},
              "tests": tests, "prior_exposure": True}
    (HERE / "fit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
