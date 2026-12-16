from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.central_commutators.run import collect
from experiments.panel_reset_orbits.run import tagged_groups
from experiments.switch_decoder.run import roots_from


def fixed_signatures(base):
    signatures = set()
    for order, perm in base["transformations"]:
        assert order == [0, 1, 2]
        signatures.add(tuple(sum(all(perm[j][v] == v for j, v in enumerate(
            (x // 25, x // 5 % 5, x % 5))) for x in orbit) for orbit in base["orbits"]))
    return sorted(signatures)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/separable_eye_orbits/result.json",
             "experiments/commuting_panel_loops/result.json"]
    corpus, policies, gates, base, paths = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows, names = corpus["full"], corpus["names"]
    assert sum(map(len, rows.values())) == 1036
    groups = next(p["groups"] for p in policies["policies"] if p["name"] == "full139")
    loops = collect(paths["policies"]["full139"]["edges"])
    caps = list(map(len, base["orbits"]))
    signs = fixed_signatures(base)
    ids = {(n, c): 83 * i + c for i, n in enumerate(names) for c in range(83)}
    results = {}
    for idx, excluded in enumerate(base["independent"]["switched"]):
        if excluded:
            continue
        hits = tagged_groups(rows, groups, gates["cases"][idx])
        root = roots_from([(ids[g[0]], ids[c], None) for g in hits for c in g[1:]], len(ids))
        loads = defaultdict(Counter)
        for (n, _), i in ids.items():
            loads[root(i)][n] += 1
        requirements = []
        relevant = {i for i, load in loads.items() if sum(load.values()) > 1}
        for n, words in loops.items():
            for path, mapping in words:
                fixed = Counter(root(ids[n, x]) for x, y in mapping.items() if x == y)
                moved = Counter(root(ids[n, x]) for x, y in mapping.items() if x != y)
                if not moved:
                    continue
                relevant.update(fixed.keys() | moved.keys())
                requirements.append(dict(n=n, path=path, fixed=fixed, moved=moved))
        solver = z3.Solver()
        solver.set(timeout=10000)
        slots = {i: [z3.Bool(f"slot_{i}_{j}") for j in range(len(caps))] for i in sorted(relevant)}
        for row in slots.values():
            solver.add(z3.PbEq([(x, 1) for x in row], 1))

        def fits(counter, orbit, limit):
            terms = [(slots[i][orbit], count) for i, count in counter.items() if count]
            return z3.PbLe(terms, limit) if terms else z3.BoolVal(True)

        for j, size in enumerate(caps):
            for n in names:
                solver.add(fits({i: loads[i][n] for i in relevant}, j, size))
        for req in requirements:
            solver.add(z3.Or(*(z3.And(*(z3.And(fits(req["fixed"], j, k),
                                            fits(req["moved"], j, caps[j] - k))
                                      for j, k in enumerate(signature))) for signature in signs)))
        status = solver.check()
        result = dict(status=str(status), relevant={i: loads[i] for i in relevant},
                      requirements=requirements)
        if status == z3.sat:
            model = solver.model()
            result["assignment"] = {i: next(j for j, x in enumerate(row) if z3.is_true(model.eval(x)))
                                    for i, row in slots.items()}
        elif status == z3.unknown:
            result["reason"] = solver.reason_unknown()
        results[idx] = result
        print(idx, status, len(relevant), len(requirements), len(signs), flush=True)
    files += ["experiments/separable_loop_capacity/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("central_commutators/run.py", "panel_reset_orbits/run.py",
                                          "switch_decoder/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=results,
        signatures=signs, capacities=caps)) + "\n")


if __name__ == "__main__":
    main()
