import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.destination_xor.run import solve


def gate_constraints(rows, groups, cover, partition, active_only=False):
    cells = [(n, raw) for n, row in rows.items() for raw in range(1, len(row) + 1)]
    index = {cell: i for i, cell in enumerate(cells)}
    label = {(n, t + 1): i for i, group in enumerate(groups) for n, t in group}
    selected = {label["E4", raw]: bit for raw, bit in zip(cover, partition, strict=True)}
    assert len(selected) == len(cover)
    other = [raw for raw in range(51, 98) if raw not in cover and label["E4", raw] in selected]
    if other:
        return dict(status="EXTRA_SWITCH", extra=other)
    toggle_groups = [[(n, t + 1) for n, t in g] for i, g in enumerate(groups) if i not in selected]
    toggle_groups += [[(n, t + 1) for i, g in enumerate(groups) if selected.get(i) == bit for n, t in g]
                      for bit in sorted(set(partition))]

    def bits(*items):
        x = 0
        for cell in items:
            x ^= 1 << index[cell]
        return x

    equations = [(bits(("E4", raw), ("E5", raw + 1)), 1) for raw in range(51, 99)]
    for group in toggle_groups:
        n, raw = group[0]
        for m, t in group[1:]:
            equations.append((bits((n, raw), (n, raw + 1), (m, t), (m, t + 1)), 0))
    if active_only:
        names = list(rows)
        equations.extend((bits((names[0], 1), (n, 1)), 0) for n in names[1:])
        equations.extend((bits((n, t + 1), (n, t + 2)), int(i in selected))
                         for i, group in enumerate(groups) for n, t in group)
    result = solve(equations)
    if result["status"] == "SAT":
        active = set(result.pop("coefficients"))
        result["bits"] = [cell for cell, i in index.items() if i in active]
    return result


def main():
    assert solve([(3, 1), (3, 0)])["status"] == "UNSAT"
    assert solve([(3, 1), (12, 1), (15, 0)])["status"] == "SAT"
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/switched_reads/result.json"]
    corpus, policy, run = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len, rows.values())) == 1036
    groups = next(p["groups"] for p in policy["policies"] if p["name"] == "full139")
    conflict, = run["policies"]["full139"]["conflicts"]
    cases = [dict(cover=cover, partition=part, result=gate_constraints(rows, groups, cover, part),
                  active=gate_constraints(rows, groups, cover, part, active_only=True))
             for cover in conflict["covers"]
             for tail in itertools.product((0, 1), repeat=3) for part in [(0, *tail)]]
    for cover in conflict["covers"]:
        print(cover, [(c["result"]["status"], c["active"]["status"]) for c in cases if c["cover"] == cover])
    files += ["experiments/plaintext_toggle_gate/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/destination_xor/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases)) + "\n")


if __name__ == "__main__":
    main()
