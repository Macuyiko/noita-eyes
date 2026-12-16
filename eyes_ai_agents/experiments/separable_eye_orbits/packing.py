from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.panel_reset_orbits.run import tagged_groups
from experiments.switch_decoder.run import roots_from


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_gate/result.json", "experiments/separable_eye_orbits/result.json"]
    corpus, policies, gates, base = [json.loads((ROOT / p).read_bytes()) for p in files]
    names, rows = corpus["names"], corpus["full"]
    groups = next(p["groups"] for p in policies["policies"] if p["name"] == "full139")
    cap = list(map(len, base["orbits"]))
    ids = {(n, c): i * 83 + c for i, n in enumerate(names) for c in range(83)}
    out = {}
    for idx, excluded in enumerate(base["independent"]["switched"]):
        if excluded:
            continue
        buckets = tagged_groups(rows, groups, gates["cases"][idx])
        root = roots_from([(ids[g[0]], ids[c], None) for g in buckets for c in g[1:]], len(ids))
        parts = defaultdict(Counter)
        for (n, _), ident in ids.items():
            parts[root(ident)][n] += 1
        loads = [v for v in parts.values() if sum(v.values()) > 1]
        solver = z3.Solver()
        solver.set(timeout=5000)
        choices = [[z3.Bool(f"component_{i}_orbit_{j}") for j in range(len(cap))]
                   for i in range(len(loads))]
        for opts in choices:
            solver.add(z3.PbEq([(x, 1) for x in opts], 1))
        for j, size in enumerate(cap):
            for n in names:
                terms = [(row[j], load[n]) for row, load in zip(choices, loads, strict=True) if load[n]]
                if terms:
                    solver.add(z3.PbLe(terms, size))
        status = solver.check()
        answer = dict(status=str(status), loads=loads, cap=cap)
        if status == z3.sat:
            model = solver.model()
            assignment = [next(j for j, x in enumerate(row) if z3.is_true(model.eval(x))) for row in choices]
            assert all(sum(load[n] for load, orbit in zip(loads, assignment) if orbit == j) <= size
                       for j, size in enumerate(cap) for n in names)
            answer["assignment"] = assignment
        out[idx] = answer
        print(idx, status, len(loads))
    files += ["experiments/separable_eye_orbits/" + p for p in ("PLAN.md", "packing.py")]
    files += ["experiments/panel_reset_orbits/run.py", "experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "packing_result.json").write_text(json.dumps(dict(hashes=hashes, cases=out)) + "\n")


if __name__ == "__main__":
    main()
