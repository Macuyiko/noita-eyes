import gzip
import hashlib
import itertools
import json
import random
import subprocess
import threading
import time
from pathlib import Path

import pysat
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERIFY = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
H = 5
LABELS = 83
TIME = 35
STATES = range(H)
CDOM = tuple(itertools.combinations(STATES, 2))
TYPES = tuple((d, e) for d in CDOM for e in CDOM if not set(d) & set(e))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def edges(rows):
    return sorted({(a, b) for r in rows for a, b in zip(r, r[1:])})


def plant(template, seed):
    rng = random.Random(seed)
    entries = []
    groups = []
    for p in range(27):
        circle = rng.sample(list(STATES), H)
        f = dict(zip(circle, circle[1:] + circle[:1], strict=True))
        entries.append([f[i] for i in STATES])
        groups.extend([(p, circle[0:3:2]), (p, circle[1:4:2]), (p, circle[4:])])
    for index in (3, 0):
        p, d = groups[index]
        groups[index:index+1] = [(p, [i]) for i in d]
    assert len(groups) == LABELS
    labels = rng.sample(range(LABELS), LABELS)
    chart = [[-1] * len(entries) for _ in STATES]
    for (p, d), c in zip(groups, labels, strict=True):
        for s in d:
            chart[s][p] = c
    state_inputs = {}
    for r in template:
        for t, c in enumerate(r):
            state_inputs.setdefault(tuple(r[:t]), {})[c] = None
    for forks in state_inputs.values():
        for c, p in zip(forks, rng.sample(range(len(entries)), len(forks)), strict=True):
            forks[c] = p
    keys = [[state_inputs[tuple(r[:t])][c] for t, c in enumerate(r)] for r in template]
    out = []
    for seq in keys:
        state = 0
        cipher = []
        for p in seq:
            cipher.append(chart[state][p])
            state = entries[p][state]
        out.append(cipher)
    return dict(seed=seed, readout=chart, moves=entries, inputs=keys, rows=out)


def cnf(pairs):
    n = len(TYPES)
    v = lambda c, t: c*n+t+1
    bad = [(i, j) for i, (_, e) in enumerate(TYPES) for j, (d, _) in enumerate(TYPES)
           if not set(e) & set(d)]
    clauses = []
    for c in range(LABELS):
        clauses.append([v(c, t) for t in range(n)])
        clauses.extend([-v(c, a), -v(c, b)] for a, b in itertools.combinations(range(n), 2))
    clauses.append([v(66, 0)])
    clauses.extend([-v(c, a), -v(d, b)] for c, d in pairs for a, b in bad)
    return n*LABELS, clauses


def solve(tag, pairs, keep):
    n, clauses = cnf(pairs)
    start = time.monotonic()
    with Solver(name="g4", bootstrap_with=clauses, with_proof=True) as solver:
        timer = threading.Timer(TIME, solver.interrupt)
        timer.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        result = dict(status=status, seconds=time.monotonic()-start, stats=solver.accum_stats(),
                      variables=n, clauses=len(clauses), bigrams=len(pairs))
        if status is True:
            values = {v for v in solver.get_model() if v > 0}
            result["types"] = [next(i for i in range(len(TYPES)) if c*len(TYPES)+i+1 in values)
                               for c in range(LABELS)]
        if status is False and keep:
            path = HERE / f"{tag}.cnf"
            path.write_text(f"p cnf {n} {len(clauses)}\n" +
                            "".join(" ".join(map(str, c)) + " 0\n" for c in clauses), encoding="ascii")
            proof = HERE / f"{tag}.drup"
            proof.write_text("\n".join(solver.get_proof()) + "\n", encoding="ascii")
            try:
                checked = subprocess.run([str(VERIFY), str(path), str(proof)], capture_output=True,
                                         text=True, timeout=90)
                checked_text = checked.stdout + checked.stderr
                result["verified"] = checked.returncode == 0 and "s VERIFIED" in checked.stdout
            except subprocess.TimeoutExpired:
                checked_text = "Proof verifier exceeded 90 seconds."
                result["verified"] = False
            log = HERE / f"{tag}.log"
            log.write_text(checked_text, encoding="utf-8")
            result["proof_artifacts"] = {f.name: sha(f.read_bytes()) for f in (path, proof, log)}
    print(tag, result["status"], round(result["seconds"], 3), result.get("verified"), flush=True)
    return result


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = list(json.loads(raw)["full"].values())
    assert sum(map(len, data)) == 1036 and len(TYPES) == 30
    controls = [plant(data, seed) for seed in (109600, 109601)]
    results = {}
    for i, p in enumerate(controls):
        results[f"plant{i}"] = solve(f"plant{i}", edges(p["rows"]), False)
        assert results[f"plant{i}"]["status"] is not False
    for name, rows in (("ordinary", data), ("external", [r[1:] for r in data])):
        results[name] = solve(name, edges(rows), True)
    report = dict(corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
                  verifier_sha256=sha(VERIFY.read_bytes()), prior_exposure=True,
                  coordinates="zero-based, header-inclusive, half-open", controls=controls,
                  types=TYPES, budget_seconds=TIME, pysat=pysat.__version__, results=results)
    (HERE / "result.json").write_bytes(json.dumps(report, separators=(",", ":")).encode())


if __name__ == "__main__":
    main()
