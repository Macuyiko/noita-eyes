from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT / "experiments/finite_permutation_state/run.py"
sys.path.insert(0, str(TIES.parent))
from run import ties

SHIFTS = sorted(Random(518).sample(range(82), 37))


def solve(rows, groups):
    model = cp_model.CpModel()
    events = {(name, t): tuple(row[t-2:t+1]) for name, row in rows.items()
              for t in range(3, len(row))}
    shifts = {}
    slots = {}
    for (name, t), (a, b, c) in events.items():
        event = name, t
        shift = shifts[event] = model.new_int_var_from_domain(
            cp_model.Domain.from_values(SHIFTS), f"shift_{name}_{t}")
        if (b, c) not in slots:
            slots[b, c] = model.new_int_var(0, 81, f"slot_{b}_{c}")
        rank = a - (a > b)
        model.add_allowed_assignments([shift, slots[b, c]],
                                      [(u, (rank + u) % 82) for u in SHIFTS])
    block = defaultdict(list)
    for (b, _), var in slots.items():
        block[b].append(var)
    for variables in block.values():
        model.add_all_different(variables)
    for group in groups:
        for cell in group[1:]:
            model.add(shifts[cell] == shifts[group[0]])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 15
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = {"status": solver.status_name(status), "seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        key = []
        for b in range(83):
            mapped = {solver.value(var): c for (middle, c), var in slots.items() if middle == b}
            unused = iter(sorted(set(range(83)) - {b} - set(mapped.values())))
            key.append([mapped[i] if i in mapped else next(unused) for i in range(82)])
        result["key"] = key
        result["key_sha256"] = sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest()
    return result


def plant(rows, groups):
    rng = Random(51801)
    key = [rng.sample([c for c in range(83) if b != c], 82) for b in range(83)]
    fixed = {}
    for group in groups:
        u = rng.choice(SHIFTS)
        fixed.update(dict.fromkeys(group, u))
    out = {}
    for name, row in rows.items():
        copy = [row[0], 66, 5]
        for t in range(3, len(row)):
            a, b = copy[-2:]
            u = fixed.get((name, t), rng.choice(SHIFTS))
            copy.append(key[b][(a - (a > b) + u) % 82])
        out[name] = copy
    return out, key


def main():
    source = ROOT / "data/corpus.json"
    rel = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert all(row[1:3] == [66, 5] for row in rows.values())
    windows = json.loads(rel.read_bytes())["maximal"]
    plant_groups = ties(windows, 11, False)
    synthetic, generator_key = plant(rows, plant_groups)
    positive = solve(synthetic, plant_groups)
    print("plant", positive["status"], positive["seconds"], flush=True)
    results = {}
    if "key" in positive:
        for gap, trim in product((11, 12), (0, 1)):
            case = solve(rows, ties(windows, gap, trim))
            results[f"{gap}_{trim}"] = case
            print(gap, trim, case["status"], case["seconds"], flush=True)
    paths = (source, rel, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    output = dict(results=results, plant=positive, plant_rows=synthetic,
                  generator_key=generator_key, shifts=SHIFTS, hashes=hashes)
    (HERE / "result.json").write_text(json.dumps(output) + "\n")


if __name__ == "__main__":
    main()
