import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "large_eye_orbits" / "result.json"
BUDGET = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def weights(rows, spans, trim):
    return Counter(tuple(sorted((x, y))) for p, a, q, b, n in spans
                   for x, y in zip(rows[p][a+trim:a+n], rows[q][b+trim:b+n], strict=True))


def solve(tag, n, count, minimum, weighted):
    m = cp_model.CpModel()
    largest = n - minimum*(count-1)
    member = [m.new_int_var(0, i, f"root{i}") for i in range(n)]
    root = [m.new_bool_var(f"is_root{i}") for i in range(n)]
    same = {}
    for i in range(n):
        m.add(member[i] == i).only_enforce_if(root[i])
        m.add(member[i] != i).only_enforce_if(~root[i])
        m.add_element(member[i], root[:i+1], 1)
        for j in range(i):
            link = m.new_bool_var(f"same{j}_{i}")
            same[j, i] = link
            m.add(member[i] == member[j]).only_enforce_if(link)
            m.add(member[i] != member[j]).only_enforce_if(~link)
    m.add(sum(root) == count)
    for i in range(n):
        friends = [same[min(i,j), max(i,j)] for j in range(n) if i != j]
        m.add_linear_constraint(sum(friends), minimum-1, largest-1)
    goal = sum(w * same[a,b] for (a,b), w in weighted.items() if a != b)
    m.maximize(goal)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 16
    solver.parameters.max_time_in_seconds = BUDGET
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(m)
    file = HERE / f"{tag}.log"
    file.write_text("".join(log), encoding="utf-8")
    output = dict(status=solver.status_name(status), bound=math.floor(solver.best_objective_bound + 1e-7),
                  branches=solver.num_branches, conflicts=solver.num_conflicts, seconds=solver.wall_time,
                  search_started="Starting search at" in "".join(log), log_sha256=sha(file.read_bytes()))
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        groups = {}
        for i, variable in enumerate(member):
            groups.setdefault(solver.value(variable), []).append(i)
        output["groups"] = list(groups.values())
        assert len(groups) == count and all(len(p) >= minimum for p in groups.values())
        output["kept_nonloops"] = round(solver.objective_value)
    print(tag, output["status"], output.get("kept_nonloops"), output["bound"], flush=True)
    return output


def control(seed):
    rng = random.Random(seed)
    labels = rng.sample(range(83), 83)
    sizes = [2]*28 + [3]*9
    groups = []
    at = 0
    for size in sizes:
        groups.append(labels[at:at+size])
        at += size
    return Counter({(min(a,b), max(a,b)): rng.randrange(1,5)
                    for p in groups for i, a in enumerate(p) for b in p[i+1:]})


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    rows = json.loads(raw)["full"]
    assert sum(map(len, rows.values())) == 1036
    prior = PRIOR.read_bytes()
    scopes = json.loads(prior)
    assert scopes["corpus_sha256"] == sha(raw)
    spans = scopes["spans"][:8]
    out = []
    w = control(109700)
    o = solve("control37", 83, 37, 2, w)
    assert "kept_nonloops" not in o or o["kept_nonloops"] <= sum(w.values())
    out.append(dict(tag="control37", count=37, minimum=2, weighted=[[a,b,v] for (a,b),v in w.items()],
                    **o))
    for count, minimum in ((37, 2), (26, 3)):
        for trim in (0, 1):
            tag = f"target{count}_{trim}"
            w = weights(rows, spans, trim)
            o = solve(tag, 83, count, minimum, w)
            out.append(dict(tag=tag, count=count, minimum=minimum, trim=trim,
                            weighted=[[a,b,v] for (a,b),v in sorted(w.items())], **o))
    payload = dict(corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
                   prior_sha256=sha(prior), prior_exposure=True, seconds=BUDGET, workers=16,
                   coordinates="zero-based, header-inclusive, half-open", spans=spans, cases=out)
    (HERE / "result.json").write_bytes(json.dumps(payload, separators=(",", ":")).encode())


if __name__ == "__main__":
    main()
