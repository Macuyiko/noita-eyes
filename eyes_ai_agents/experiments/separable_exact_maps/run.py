from collections import defaultdict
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


def solve(names, edges, buckets, counts, width=83, seconds=45):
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
    perms = []
    for index, (a, b, pairs) in enumerate(edges):
        actions = []
        for axis, row in enumerate(counts):
            table = z3.Function(f"g_{index}_{axis}", z3.BitVecSort(3), z3.BitVecSort(3))
            values = [table(z3.BitVecVal(i, 3)) for i in range(5)]
            solver.add(z3.Distinct(values))
            for i, x in enumerate(values):
                solver.add(z3.Or(*(x == j for j in range(5) if row[i] == row[j])))
            actions.append(table)
        for x, y in pairs:
            solver.add(*(op(old) == new for op, old, new in zip(actions, positions[a, x],
                                                               positions[b, y], strict=True)))
        perms.append(actions)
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
        result.update(points=points, perms=[[[concrete(op(z3.BitVecVal(i, 3))) for i in range(5)]
                                           for op in actions] for actions in perms])
    elif status == z3.unknown:
        result["reason"] = solver.reason_unknown()
    return result


def known_edges(rows, groups, case):
    labels = {(n, t + 1): i for i, g in enumerate(groups) for n, t in g}
    affected = {labels["E4", t] for t in case["cover"]}

    def gate(n, t):
        d = rows[n][t - 1] // case["place"] % 5
        return (case["mask"] >> d) & 1

    result = []
    for a, b, lo, hi, shift in runs(rows, groups):
        pairs = sorted({(rows[a][t], rows[b][t + shift]) for t in range(lo, hi)
                        if labels[a, t] not in affected or gate(a, t) == gate(b, t + shift)})
        if len(pairs) >= 2:
            result.append((a, b, pairs))
    return result


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/separable_eye_orbits/result.json"]
    corpus, policy, gates, base = [json.loads((ROOT / p).read_bytes()) for p in files]
    names, rows = corpus["names"], corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    counts = base["counts"]
    toy = solve(["a", "b"], [("a", "b", [(0, 1), (1, 2), (2, 0)])], [], counts, seconds=3)
    assert toy["status"] == "sat"
    assert solve(["a", "b"], [("a", "b", [(0, 1), (0, 2)])], [], counts,
                 seconds=3)["status"] == "unsat"
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    output = {}
    for i, excluded in enumerate(base["independent"]["switched"]):
        if not excluded:
            case = gates["cases"][i]
            edges = known_edges(rows, groups, case)
            buckets = tagged_groups(rows, groups, case)
            answer = solve(names, edges, buckets, counts)
            output[i] = dict(answer=answer, edges=edges, buckets=buckets)
            print(i, answer["status"], answer["seconds"], flush=True)
    files += ["experiments/separable_exact_maps/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/panel_reset_orbits/run.py", "experiments/switched_reads/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=output,
        fixture=toy)) + "\n")


if __name__ == "__main__":
    main()
