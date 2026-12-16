"""Exact factor-language feasibility for five hidden states."""
import hashlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

from pysat.formula import IDPool
from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PLANTS = ROOT / "experiments/five_state_raw/covered_inputs.json"
SHUFFLES = ROOT / "experiments/clock_adjacent_palettes/result.json"
STATES = range(5)
LABELS = range(83)
BUDGET = 300_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def factors(rows, length):
    return {tuple(row[t:t+length]) for row in rows for t in range(len(row)-length+1)}


def cnf(rows, length):
    pool = IDPool()
    edge = {(x, s, t): pool.id(("edge", x, s, t)) for x in LABELS
            for s in STATES for t in STATES if s != t}
    incoming = {(x, t): pool.id(("in", x, t)) for x in LABELS for t in STATES}
    outgoing = {(x, s): pool.id(("out", x, s)) for x in LABELS for s in STATES}
    clauses = []
    for x in LABELS:
        for s in STATES:
            out = [edge[x, s, t] for t in STATES if t != s]
            ent = [edge[x, t, s] for t in STATES if t != s]
            clauses.extend([-a, -b] for a, b in combinations(out, 2))
            for group, flag in ((out, outgoing[x, s]), (ent, incoming[x, s])):
                clauses.append([-flag, *group])
                clauses.extend([flag, -e] for e in group)
            clauses.append([-incoming[x, s], -outgoing[x, s]])
    words = sorted(factors(rows, length))
    # Any observed transition can name its two different states 0 and 1.
    clauses.append([edge[rows[0][0], 0, 1]])
    for word in words:
        first, last = word[0], word[-1]
        options = []
        for s in STATES:
            positions = (s,) if length == 2 else tuple(t for t in STATES if t != s)
            for t in positions:
                w = pool.id(("factor", word, s, t))
                options.append(w)
                clauses.append([-w, incoming[first, s]])
                clauses.append([-w, outgoing[last, t]])
                if length == 3:
                    clauses.append([-w, edge[word[1], s, t]])
        clauses.append(options)
    return edge, clauses, pool.top, len(words)


def chart(physical):
    readout, perm = physical["readout"], physical["permutations"]
    return {(x, s, perm[i][s]) for s in STATES for i, x in enumerate(readout[s])}


def evaluate(tab, rows):
    edge = {(x, s): t for x, s, t in tab}

    def accepts(seq):
        available = set(STATES)
        for x in seq:
            available = {edge[x, s] for s in available if (x, s) in edge}
            if not available:
                return False
        return True

    out = {"panels": sum(map(accepts, rows))}
    for k in (2, 3, 4, 5):
        cls = factors(rows, k)
        out[str(k)] = [sum(map(accepts, cls)), len(cls)]
    return out


def solve(task):
    name, fitted, reserve, length, actual_chart = task
    edges, clauses, count, words = cnf(fitted, length)
    pinned = None
    if actual_chart is not None:
        x, a, b = next(e for e in sorted(actual_chart) if e[0] == fitted[0][0])
        reorder = {old: new for new, old in enumerate([a, b, *(s for s in STATES if s not in (a, b))])}
        true_edges = {(x, reorder[s], reorder[t]) for x, s, t in actual_chart}
        with Cadical195(bootstrap_with=clauses) as solver:
            pinned = solver.solve(assumptions=[idx if tr in true_edges else -idx for tr, idx in edges.items()])
            assert pinned
    with Cadical195(bootstrap_with=clauses, with_proof=True) as solver:
        solver.conf_budget(BUDGET)
        verdict = solver.solve_limited()
        out = dict(status={True: "SAT", False: "UNSAT", None: "UNKNOWN"}[verdict],
                   pinned=pinned, factors=words, variables=count, clauses=len(clauses),
                   stats=solver.accum_stats())
        if verdict is True:
            model = set(solver.get_model())
            table = sorted(e for e, idx in edges.items() if idx in model)
            out.update(table=table, table_sha256=sha(bytes(sum((list(e) for e in table), []))),
                       fitted=evaluate(table, fitted), reserve=evaluate(table, reserve))
        elif verdict is False:
            proof = solver.get_proof()
            dimacs = f"p cnf {count} {len(clauses)}\n" + "".join(
                " ".join(map(str, c)) + " 0\n" for c in clauses)
            if proof:
                (HERE / f"{name}.cnf").write_bytes(dimacs.encode("ascii"))
                (HERE / f"{name}.drat").write_bytes(("\n".join(proof) + "\n").encode("ascii"))
                out["proof_lines"] = len(proof)
    print(name, out["status"], out["stats"], flush=True)
    return name, out


def main():
    data = json.loads(CORPUS.read_bytes())
    eyes = [data["full"][name] for name in data["names"]]
    source = json.loads(PLANTS.read_bytes())["source0"]
    plant = [source["full"][name] for name in data["names"]]
    shuffle = json.loads(SHUFFLES.read_bytes())["cases"]["euler-0-112701"]["rows"]
    cases = {"eyes-0": eyes, "eyes-1": [p[1:] for p in eyes], "plant": plant, "shuffle": shuffle}
    assert [sum(map(len, p)) for p in cases.values()] == [1036, 1027, 1036, 1036]
    truth = chart(source["key"])
    tasks = []
    for name, rows in cases.items():
        for scope in ("full", "train"):
            if scope == "train" and name == "eyes-1":
                continue
            fitted, reserve = (rows, []) if scope == "full" else (rows[:7], rows[7:])
            for length in (2, 3):
                tasks.append((f"{name}-{scope}-{length}", fitted, reserve, length,
                              truth if name == "plant" else None))
    with ProcessPoolExecutor(max_workers=7) as pool:
        results = dict(pool.map(solve, tasks))
    out = dict(budget=BUDGET, cases=cases, results=results,
               hashes={p.name: sha(p.read_bytes()) for p in (CORPUS, PLANTS, SHUFFLES, Path(__file__))})
    (HERE / "result.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
