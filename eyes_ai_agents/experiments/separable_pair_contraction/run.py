from collections import defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path
import sys
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.panel_reset_orbits.run import tagged_groups
from experiments.switched_reads.run import runs


def solve(names, edges, buckets, counts, width=83, seconds=60):
    solver = z3.Solver()
    solver.set(timeout=1000 * seconds)
    shape = [(x // 25, x // 5 % 5, x % 5) for x in range(width)]
    used = {n: set() for n in names}
    for a, b, pairs in edges:
        for x, y in pairs:
            used[a].add(x)
            used[b].add(y)
    for group in buckets:
        for n, x in group:
            used[n].add(x)
    positions = {}
    classes = {}
    for n in names:
        for c in sorted(used[n]):
            digits = z3.BitVecs(f"p_{n}_{c}_0 p_{n}_{c}_1 p_{n}_{c}_2", 3)
            x, y, z = digits
            solver.add(z3.ULE(y, 4), z3.ULE(z, 4),
                       z3.Or(z3.ULE(x, 2), z3.And(x == 3, z3.Or(y == 0,
                             z3.And(y == 1, z3.ULE(z, 2))))))
            positions[n, c] = digits
            classes[n, c] = tuple(
                z3.If(digit == 0, row[0], z3.If(digit == 1, row[1],
                      z3.If(digit == 2, row[2], z3.If(digit == 3, row[3], row[4]))))
                for digit, row in zip(digits, counts, strict=True))
        if len(used[n]) > 1:
            solver.add(z3.Distinct([z3.Concat(*positions[n, c]) for c in sorted(used[n])]))
    for group in buckets:
        first = classes[tuple(group[0])]
        for cell in group[1:]:
            solver.add(*(a == b for a, b in zip(first, classes[tuple(cell)], strict=True)))
    parent = {}

    def root(key):
        parent.setdefault(key, key)
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for a, b, pairs in edges:
        for x, y in pairs:
            solver.add(*(u == v for u, v in zip(classes[a, x], classes[b, y], strict=True)))
        for (x, y), (u, v) in combinations(pairs, 2):
            if (x == u) != (y == v):
                solver.add(z3.BoolVal(False))
                continue
            if x == u:
                continue
            p = (a, min(x, u), max(x, u))
            q = (b, min(y, v), max(y, v))
            parent[root(p)] = root(q)
    for key in parent:
        old = root(key)
        if old != key:
            n, x, y = key
            m, u, v = old
            solver.add(*((a == b) == (c == d) for a, b, c, d in zip(
                positions[n, x], positions[n, y], positions[m, u], positions[m, v], strict=True)))
    print("start", len(positions), len(edges), len(solver.assertions()), flush=True)
    start = time.monotonic()
    status = solver.check()
    result = dict(status=str(status), seconds=time.monotonic() - start,
                  assertions=len(solver.assertions()), coordinates=len(positions))
    if status == z3.sat:
        model = solver.model()
        def concrete(x):
            return model.eval(x, model_completion=True).as_long()
        points = {n: {c: list(map(concrete, positions[n, c])) for c in used[n]} for n in names}
        perms = []
        for a, b, pairs in edges:
            maps = []
            for axis, row in enumerate(counts):
                pairs_ = [(points[a][x][axis], points[b][y][axis]) for x, y in pairs]
                relation = dict(pairs_)
                assert all(relation[x] == y for x, y in pairs_)
                for size in sorted(set(row)):
                    domain = {i for i, count in enumerate(row) if count == size}
                    relation.update(zip(sorted(domain - relation.keys()),
                                        sorted(domain - set(relation.values())), strict=True))
                maps.append([relation[x] for x in range(5)])
            perms.append(maps)
        result.update(points=points, perms=perms)
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result



def main():
    files = ["data/corpus.json", "experiments/separable_eye_orbits/result.json",
             "experiments/separable_exact_maps/result.json"]
    corpus, base, previous = [json.loads((ROOT / p).read_bytes()) for p in files]
    assert sum(map(len, corpus["full"].values())) == 1036
    counts = base["counts"]
    fixture = solve(["a", "b"], [("a", "b", [(0, 1), (1, 2), (2, 0)])], [], counts, seconds=3)
    assert fixture["status"] == "sat"
    assert solve(["a", "b"], [("a", "b", [(0, 1), (0, 2)])], [], counts,
                 seconds=3)["status"] == "unsat"
    cases = {}
    for i, case in previous["cases"].items():
        answer = solve(corpus["names"], case["edges"], case["buckets"], counts)
        cases[i] = dict(answer=answer, edges=case["edges"], buckets=case["buckets"])
        print(i, answer["status"], answer["seconds"], flush=True)
    files += ["experiments/separable_pair_contraction/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases,
        fixture=fixture)) + "\n")


if __name__ == "__main__":
    main()
