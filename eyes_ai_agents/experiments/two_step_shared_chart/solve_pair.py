import hashlib
import json
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = runpy.run_path(str(HERE / "run.py"))
Q = 83
PAIR = (41, 42)
WIDTH = 41


def solve(tree, domains, seconds):
    labels, links, paths = tree
    model = cp_model.CpModel()
    chart = [model.new_int_var_from_domain(cp_model.Domain.from_values(list(BASE["indices"](sites))), f"q{c}")
             for c, sites in enumerate(domains)]
    model.add_all_different(chart)
    parents = [-1] * len(labels)
    depth = [0] * len(labels)
    balances = [0] * len(labels)
    for node, children in enumerate(links):
        for child in children.values():
            parents[child] = node
            depth[child] = depth[node] + 1
        if node != 0 and children:
            before = balances[parents[node]]
            after = model.new_int_var(0, depth[node], f"balance{node}")
            model.add(after == before + model.new_bool_var(f"step{node}"))
            balances[node] = after
    for node in range(1, len(labels)):
        t = depth[node] - 1
        base = (t * PAIR[0]) % Q
        count = balances[parents[node]]
        carry = model.new_int_var(0, (base + t + WIDTH - 1) // Q, f"carry{node}")
        slot = chart[labels[node]] + Q * carry - count - base
        model.add(slot >= 0)
        model.add(slot < WIDTH)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    lines = []
    solver.log_callback = lines.append
    status = solver.solve(model)
    witness = None
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        q = [solver.value(v) for v in chart]
        x = [0] * len(labels)
        plaintext = []
        strides = []
        for node in range(1, len(labels)):
            t = depth[node] - 1
            before = balances[parents[node]]
            count = before if isinstance(before, int) else solver.value(before)
            x[node] = (t * PAIR[0] + count) % Q
        for path in paths:
            p = [(q[labels[node]] - x[node]) % Q for node in path]
            assert all(0 <= v < WIDTH for v in p)
            s = [(x[j] - x[i]) % Q for i, j in zip(path, path[1:])]
            assert all(v in PAIR for v in s)
            plaintext.append(p)
            strides.append(s)
        witness = {"chart": q, "inputs": plaintext, "steps": strides}
    return {"status": solver.status_name(status), "seconds": solver.wall_time,
            "branches": solver.num_branches, "conflicts": solver.num_conflicts,
            "search": any("Starting search" in line for line in lines), "log": "".join(lines),
            "witness": witness}


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    inputs = json.loads(raw)
    frame = (HERE / "result.json").read_bytes()
    previous = json.loads(frame)
    assert previous["corpus_sha256"] == hashlib.sha256(raw).hexdigest()
    rows = [inputs["full"][name] for name in inputs["names"]]
    oracle = BASE["WHEEL"]["build_trie"]
    trials = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        control = next(p for p in previous["controls"] if p[0] == framing and p[2] == list(PAIR))
        chars = oracle(control[4])
        _, domains, _ = BASE["filter_chart"](chars, PAIR, WIDTH)
        check = solve(chars, domains, 20)
        print(framing, "control", check["status"], check["search"], check["branches"], flush=True)
        fit = None
        if check["witness"]:
            target = oracle([row[skip:] for row in rows])
            candidate = next(p for p in previous["cases"][framing]["outcomes"] if p[1] == list(PAIR))
            fit = solve(target, candidate[5], 40)
            print(framing, "target", fit["status"], fit["search"], fit["branches"], flush=True)
        trials[framing] = {"control": check, "target": fit}
    record = {"pair": PAIR, "width": WIDTH, "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "propagation_sha256": hashlib.sha256(frame).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open", "trials": trials,
              "prior_exposure": True}
    (HERE / "solve_pair.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
