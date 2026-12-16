from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT / "experiments/finite_permutation_state/run.py"
sys.path.insert(0, str(TIES.parent))
from run import ties


def rank(a, b, convention):
    return a - (a > b) if convention == "ascending" else (a-b-1) % 83


def screen(events, groups, convention):
    allowed = defaultdict(lambda: set(range(82)))
    seen = defaultdict(list)
    for group in groups:
        for p, q in combinations(group, 2):
            a, b, c = events[p]
            d, e, f = events[q]
            if c > f:
                p, q = q, p
                a, b, c, d, e, f = d, e, f, a, b, c
            delta = rank(a, b, convention) - rank(d, e, convention)
            corrections = {0} if b == e and c == f else {-1, 0, 1}
            possibilities = {(delta + t) % 82 for t in corrections}
            if c == f:
                possibilities &= {0}
            allowed[c, f] &= possibilities
            seen[c, f].append([p, q, sorted(possibilities)])
            if not allowed[c, f]:
                return {"status": "PAIR_CONTRADICTION", "outputs": [c, f], "witness": seen[c, f]}


def solve(events, groups, convention):
    certificate = screen(events, groups, convention)
    if certificate:
        return certificate
    model = cp_model.CpModel()
    order = [model.new_int_var(0, 82, f"q_{c}") for c in range(83)]
    model.add_all_different(order)
    shifts = {}
    for group in groups:
        for cell in group:
            if cell in shifts:
                continue
            a, b, c = events[cell]
            flag = model.new_bool_var(f"q_{c}_after_{b}")
            model.add(order[c] > order[b]).only_enforce_if(flag)
            model.add(order[c] < order[b]).only_enforce_if(flag.Not())
            shift = shifts[cell] = model.new_int_var(0, 81, f"u_{cell}")
            wrap = model.new_bool_var(f"wrap_{cell}")
            model.add(shift == order[c] - flag - rank(a, b, convention) + 82 * wrap)
        for cell in group[1:]:
            model.add(shifts[cell] == shifts[group[0]])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 15
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = {"status": solver.status_name(status), "seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result["order"] = [solver.value(q) for q in order]
    return result


def main():
    for convention in ("ascending", "ring"):
        planted_order = list(reversed(range(83)))
        controls = {}
        for j, (a, b) in enumerate([(0, 1), (1, 2), (61, 42), (75, 2)]):
            emitted = [c for c in planted_order if c != b][(rank(a, b, convention) + 27) % 82]
            controls[j] = (a, b, emitted)
        result = solve(controls, [list(controls)], convention)
        assert "order" in result

    source = ROOT / "data/corpus.json"
    relations = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert all(row[1:3] == [66, 5] for row in rows.values())
    windows = json.loads(relations.read_bytes())["maximal"]
    events = {(name, t): row[t-2:t+1] for name, row in rows.items() for t in range(3, len(row))}
    results = {}
    for convention, gap, trim in product(("ascending", "ring"), (11, 12), (0, 1)):
        result = solve(events, ties(windows, gap, trim), convention)
        name = f"{convention}_{gap}_{trim}"
        results[name] = result
        print(name, result, flush=True)
    paths = (source, relations, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps(dict(results=results, hashes=hashes), indent=2)+"\n")


if __name__ == "__main__":
    main()
