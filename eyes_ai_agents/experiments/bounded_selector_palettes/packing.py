import hashlib
import json
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SECONDS = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def solve(hyperedges, width, title):
    m = cp_model.CpModel()
    x = [[m.new_bool_var(f"eye{c}_{p}") for p in range(37)] for c in range(83)]
    for uses in x:
        m.add_linear_constraint(sum(uses), 1, 2)
    for c in range(37):
        m.add_linear_constraint(sum(x[a][c] for a in range(83)), 2, width)
    container = [[m.new_bool_var(f"part{g}_{p}") for p in range(37)] for g in range(len(hyperedges))]
    for edge, flags in zip(hyperedges, container, strict=True):
        m.add_exactly_one(flags)
        for p, flag in enumerate(flags):
            m.add_bool_and(x[a][p] for a in edge).only_enforce_if(flag)
    m.add(container[-1][0] == 1)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = SECONDS
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    lines = []
    solver.log_callback = lines.append
    status = solver.solve(m)
    log = HERE / (title + ".log")
    log.write_text("".join(lines), encoding="utf-8")
    value = dict(status=solver.status_name(status), width=width, branches=solver.num_branches,
                 conflicts=solver.num_conflicts, seconds=solver.wall_time,
                 search_started="Starting search at" in "".join(lines), log_sha256=sha(log.read_bytes()))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        value["cover"] = [[c for c in range(83) if solver.value(x[c][p])] for p in range(37)]
    print(title, value["status"], value["branches"], flush=True)
    return value


def assign(required, palettes):
    owner = {}
    for i, group in enumerate(palettes):
        used = set()

        def claim(selector):
            for c in palettes[selector]:
                if c in used:
                    continue
                used.add(c)
                if c not in owner or claim(owner[c]):
                    owner[c] = selector
                    return True
            return False

        assert claim(i)
    assert len(owner) == 37
    answer = []
    for need in required:
        s = set(need)
        answer.append(next(p for p,g in enumerate(palettes) if s <= set(g)))
    for c, p in owner.items():
        index = next(i for i,g in enumerate(required) if g == [c])
        answer[index] = p
    assert set(answer) == set(range(37))
    return answer


def main():
    base = (HERE / "result.json").read_bytes()
    old = json.loads(base)
    raw = (ROOT / "data/corpus.json").read_bytes()
    assert old["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    base_code = runpy.run_path(str(HERE / "run.py"))
    results = []
    for case in old["tests"]:
        trim = case["trim"]
        required = [list(base_code["labels"](g)) for g in base_code["build"](rows, old["spans"], trim)[0]]
        assert {g[0] for g in required if len(g) == 1} == set(range(83))
        values = []
        for width in (16, 20):
            title = f"p{trim}_{width}"
            result = solve(sorted(case["maximal"],key=lambda r:(len(r),r)), width, title)
            if "cover" in result:
                result["assignment"] = assign(required, result["cover"])
            values.append(dict(tag=title, **result))
        results.append(dict(trim=trim, outcomes=values))
    packet = dict(prior_sha256=sha(base), source_sha256=sha(Path(__file__).read_bytes()),
                  time_budget=SECONDS, tests=results)
    (HERE / "packing.json").write_text(json.dumps(packet, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
