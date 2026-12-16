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


def older(a, b, convention):
    return a - (a > b) if convention == "ascending" else (a-b-1) % 83


def solve(events, groups, convention, exact):
    model = cp_model.CpModel()
    q = [model.new_int_var(0, 82 if exact else 81, f"q{i}") for i in range(83)]
    phase = [model.new_int_var(0, 81, f"p{i}") for i in range(83)]
    model.add(phase[5] == 0)
    if exact:
        model.add_all_different(q)
    flag = {}
    shifts = {}
    assumptions = {}
    for i, group in enumerate(groups):
        for cell in group:
            if cell in shifts:
                continue
            a, b, c = events[cell]
            if (b, c) not in flag:
                bit = flag[b, c] = model.new_bool_var(f"bit{b}_{c}")
                if exact:
                    model.add(q[c] > q[b]).only_enforce_if(bit)
                    model.add(q[c] < q[b]).only_enforce_if(bit.Not())
            u = shifts[cell] = model.new_int_var(0, 81, f"u{cell}")
            wrap = model.new_int_var(-2, 2, f"wrap{cell}")
            model.add(u == q[c] - flag[b, c] + phase[b] - older(a, b, convention) + 82 * wrap)
        use = model.new_bool_var(f"group{i}")
        for cell in group[1:]:
            model.add(shifts[cell] == shifts[group[0]]).only_enforce_if(use)
        model.add_assumption(use)
        assumptions[use.index] = i
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 12
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    result = dict(status=solver.status_name(status), seconds=solver.wall_time)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result.update(order=[solver.value(x) for x in q], phase=[solver.value(x) for x in phase])
    if status == cp_model.INFEASIBLE:
        result["core"] = [assumptions[i] for i in solver.sufficient_assumptions_for_infeasibility()]
    return result


def audit_key(events, groups, convention, key):
    q, phase = key["order"], key["phase"]
    order = sorted(range(83), key=q.__getitem__)
    for group in groups:
        codes = set()
        for cell in group:
            a, b, c = events[cell]
            local = [x for x in order if x != b]
            u = (local.index(c) + phase[b] - older(a, b, convention)) % 82
            assert local[(older(a, b, convention) + u - phase[b]) % 82] == c
            codes.add(u)
        assert len(codes) == 1


def main():
    rng = Random(521)
    for convention in ("ascending", "ring"):
        order = rng.sample(range(83), 83)
        phase = [rng.randrange(82) for _ in range(83)]
        cells = {}
        groups = []
        for u in range(8):
            group = []
            for j in range(4):
                a, b = rng.sample(range(83), 2)
                c = [x for x in order if x != b][(older(a, b, convention) + u - phase[b]) % 82]
                cell = u, j
                cells[cell] = a, b, c
                group.append(cell)
            groups.append(group)
        gate = solve(cells, groups, convention, True)
        assert "order" in gate, gate
        audit_key(cells, groups, convention, gate)

    source = ROOT / "data/corpus.json"
    relations = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    windows = json.loads(relations.read_bytes())["maximal"]
    cells = {(name, t): row[t-2:t+1] for name, row in rows.items() for t in range(3,len(row))}
    results = {}
    for convention, gap, trim in product(("ascending", "ring"), (11, 12), (0, 1)):
        groups = ties(windows, gap, trim)
        entry = {}
        for exact in (False, True):
            result = solve(cells, groups, convention, exact)
            entry[str(int(exact))] = result
            print(convention, gap, trim, exact, result["status"],
                  len(result.get("core", ())), result["seconds"], flush=True)
            if "core" in result:
                core = [groups[i] for i in result["core"]]
                check = solve(cells, core, convention, exact)
                result["core_recheck"] = check["status"]
                break
            if exact and "order" in result:
                audit_key(cells, groups, convention, result)
        results[f"{convention}_{gap}_{trim}"] = entry
    paths = (source, relations, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps(dict(results=results, hashes=hashes), indent=2)+"\n")


if __name__ == "__main__":
    main()
