import hashlib
import json
import runpy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE_FILE = ROOT / "experiments/two_step_shared_chart/run.py"
BASE = runpy.run_path(str(BASE_FILE))
PRIOR = BASE_FILE.with_name("result.json")
Q = 83


def mirror(pair):
    a, b = pair
    return Q - b, Q - a


def solve(tree, pair, width, domains, seconds, presolve):
    labels, links, paths = tree
    a, b = pair
    model = cp_model.CpModel()
    ranks = [model.new_int_var_from_domain(cp_model.Domain.from_values(list(BASE["indices"](d))), f"q{c}")
             for c, d in enumerate(domains)]
    model.add_all_different(ranks)
    parents = [-1] * len(labels)
    depths = [0] * len(labels)
    balances = [0] * len(labels)
    for node, children in enumerate(links):
        for child in children.values():
            parents[child] = node
            depths[child] = depths[node] + 1
        if node and children:
            balances[node] = model.new_int_var(0, depths[node], f"large{node}")
            model.add(balances[node] == balances[parents[node]] + model.new_bool_var(f"step{node}"))
    for node in range(1, len(labels)):
        t = depths[node] - 1
        base = t * a % Q
        balance_term = (b - a) * balances[parents[node]]
        wraps = model.new_int_var(0, (base + (b - a) * t + width - 1) // Q, f"wrap{node}")
        model.add_linear_constraint(ranks[labels[node]] + Q * wraps - balance_term, base, base + width - 1)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1 if presolve else 16
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.stop_after_presolve = presolve
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    lines = []
    solver.log_callback = lines.append
    status = solver.solve(model)
    out = {"status": solver.status_name(status), "search": any("Starting search" in row for row in lines),
           "seconds": solver.wall_time, "branches": solver.num_branches, "conflicts": solver.num_conflicts}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) and not presolve:
        q = [solver.value(var) for var in ranks]
        before = [0] * len(labels)
        for node in range(1, len(labels)):
            value = balances[parents[node]]
            before[node] = ((depths[node] - 1) * a + (b - a) *
                            (value if isinstance(value, int) else solver.value(value))) % Q
        actual = [[(q[labels[node]] - before[node]) % Q for node in path] for path in paths]
        steps = [[(before[y] - before[x]) % Q for x, y in zip(path, path[1:])] for path in paths]
        assert all(0 <= p < width for r in actual for p in r)
        assert all(s in pair for r in steps for s in r)
        out["witness"] = {"chart": q, "selectors": actual, "steps": steps}
    if not presolve:
        out["log"] = "\n".join(lines)
    return out


def schedule(job):
    pair, width, domains, tree = job
    return [pair, width, solve(tree, pair, width, domains, 0.35, True)]


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(corpus)
    prior_raw = PRIOR.read_bytes()
    prior = json.loads(prior_raw)
    assert prior["corpus_sha256"] == hashlib.sha256(corpus).hexdigest()
    full = [data["full"][name] for name in data["names"]]
    assert sum(map(len, full)) == 1036
    results = {}
    build = BASE["WHEEL"]["build_trie"]
    for framing, skip in (("ordinary", 0), ("external", 1)):
        tree = build([row[skip:] for row in full])
        controls = []
        for index, (pair, width) in enumerate((((41, 42), 41), ((30, 53), 23))):
            plant, known = BASE["plant"](tree, pair, width, 108200 + 10 * skip + index)
            t = build(plant)
            propagated = BASE["filter_chart"](t, pair, width)[1]
            result = solve(t, pair, width, propagated, 15, False)
            controls.append({"pair": pair, "width": width, "panels": plant, "source_chart": known, "result": result})
        candidates = {tuple(row[1]): row for row in prior["cases"][framing]["outcomes"]
                      if row[3] == "stable" and row[1] != [41, 42]}
        assert all(mirror(p) in candidates for p in candidates)
        jobs = [(p, row[2], row[5], tree) for p, row in candidates.items() if p <= mirror(p)]
        with ProcessPoolExecutor(max_workers=8) as pool:
            presolve = list(pool.map(schedule, jobs, chunksize=4))
        encountered = {tuple(pair): rec["status"] for pair, _, rec in presolve}
        closed = [p for p in candidates if encountered[min(p, mirror(p))] == "INFEASIBLE"]
        print(framing, "presolve", len(jobs), len(closed), flush=True)
        sample = sorted((job for job in jobs if encountered[job[0]] != "INFEASIBLE"),
                        key=lambda j: (sum(d.bit_count() for d in j[2]), j[0]))[:4]
        if all(rec["result"].get("witness") for rec in controls):
            attempts = []
            for pair, width, domains, t in sample:
                result = solve(t, pair, width, domains, 12, False)
                attempts.append([pair, width, result])
                print(framing, pair, result["status"], result["search"], flush=True)
        else:
            attempts = []
        results[framing] = {"controls": controls, "presolve": presolve, "closed_in_presolve": closed,
                            "active_attempts": attempts}
    out = {"corpus_sha256": hashlib.sha256(corpus).hexdigest(),
           "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "prior_sha256": hashlib.sha256(prior_raw).hexdigest(),
           "helper_sha256": hashlib.sha256(BASE_FILE.read_bytes()).hexdigest(),
           "coordinates": "zero-based, header-inclusive, half-open",
           "prior_exposure": True, "frames": results}
    (HERE / "result.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
