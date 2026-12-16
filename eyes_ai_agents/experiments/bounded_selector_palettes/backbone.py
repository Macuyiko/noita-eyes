import hashlib
import json
import runpy
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SECONDS = 7


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def optimize(need, labels, count):
    m = cp_model.CpModel()
    choices = {label: [m.new_bool_var(f"e{label}_{j}") for j in range(count)] for label in labels}
    for row in choices.values():
        m.add_linear_constraint(sum(row), 1, 2)
    m.add(sum(p for row in choices.values() for p in row) <= 80+12+2*count)
    width = m.new_int_var(2, 80, "width")
    spans = [sum(row[i] for row in choices.values()) for i in range(count)]
    for n in spans:
        m.add(n >= 2)
        m.add(n <= width)
    for a,b in zip(spans, spans[1:]):
        m.add(a >= b)
    for gi, requirement in enumerate(need):
        options = [m.new_bool_var(f"part{gi}_{j}") for j in range(count)]
        m.add_exactly_one(options)
        for i, flag in enumerate(options):
            m.add_bool_and(choices[label][i] for label in requirement).only_enforce_if(flag)
    m.minimize(width)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = SECONDS
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(m)
    result = dict(status=solver.status_name(status), count=count, branches=solver.num_branches,
                  conflicts=solver.num_conflicts, seconds=solver.wall_time,
                  search_started="Starting search at" in "".join(log))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result["classes"] = [[label for label,row in choices.items() if solver.value(row[i])]
                             for i in range(count)]
    return result, "".join(log)


def complete(backbone, need):
    other = [1,2]
    lone = [1,35]
    base = backbone + [other, lone]
    remaining = 37-len(base)
    spare = [c for c in range(83) if sum(c in p for p in base) == 1]
    assert len(spare) >= 2*remaining
    palettes = base + [spare[2*i:2*i+2] for i in range(remaining)]
    assign = runpy.run_path(str(HERE / "packing.py"))["assign"]
    return dict(palettes=palettes, assignment=assign(need, palettes))


def main():
    old = (HERE / "result.json").read_bytes()
    input = json.loads(old)
    raw = (ROOT / "data/corpus.json").read_bytes()
    assert input["corpus_sha256"] == sha(raw)
    rows = json.loads(raw)["full"]
    out = []
    for test in input["tests"]:
        req = [sorted({rows[p][i] for p,i in g}) for g in test["groups"]]
        assert {tuple(g) for g in req if set(g) & {1,2,35}} == {(1,), (2,), (35,), (1,2)}
        scopes = [g for g in test["maximal"] if not set(g) & {1,2,35}]
        trials = []
        for width in (2,3,4):
            receipt, captured = optimize(scopes, sorted(set(range(83)) - {1,2,35}), width)
            tag = f"backbone_{test['trim']}_{width}"
            log = HERE / (tag+".log")
            log.write_text(captured, encoding="utf-8")
            receipt.update(tag=tag, log_sha256=sha(log.read_bytes()))
            if "classes" in receipt:
                witness = complete(receipt["classes"], req)
                receipt.update(witness)
                receipt["width"] = max(map(len, witness["palettes"]))
            trials.append(receipt)
            print(tag, receipt["status"], receipt.get("width"), flush=True)
        out.append(dict(trim=test["trim"], trials=trials))
    packet = dict(prior_sha256=sha(old), source_sha256=sha(Path(__file__).read_bytes()),
                  assignment_source_sha256=sha((HERE / "packing.py").read_bytes()),
                  time_cap=SECONDS, cases=out)
    (HERE / "backbone.json").write_text(json.dumps(packet, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
