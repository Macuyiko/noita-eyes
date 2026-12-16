import hashlib
import json
import runpy
import subprocess
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIM = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
WHEEL = runpy.run_path(str(ROOT / "experiments/adaptive_wheel_windows/run.py"))
Q = 83
PAIR = (41, 42)
K = 41


def build(panels):
    labels, links, _ = WHEEL["build_trie"](panels)
    cnf, ids = CNF(), IDPool()

    def exactly(variables):
        cnf.append(variables)
        cnf.extend(CardEnc.atmost(variables, 1, vpool=ids, encoding=EncType.seqcounter))

    chart = [[ids.id(("symbol", c, x)) for x in range(Q)] for c in range(Q)]
    for options in chart:
        exactly(options)
    for x in range(Q):
        exactly([options[x] for options in chart])

    domains = [{0: ids.id(("anchor", 0, 0))}] + [None] * (len(labels) - 1)
    cnf.append(list(domains[0].values()))
    for node, attachments in enumerate(links):
        if not attachments:
            continue
        before = domains[node]
        for label, child in attachments.items():
            source = chart[label]
            for x, old in before.items():
                cnf.append([-old, *(source[(x + i) % Q] for i in range(K))])
            if links[child]:
                destinations = {(x + move) % Q for x in before for move in PAIR}
                after = {x: ids.id(("anchor", child, x)) for x in sorted(destinations)}
                exactly(list(after.values()))
                for x, old in before.items():
                    cnf.append([-old, *(after[(x + s) % Q] for s in PAIR)])
                domains[child] = after
    return cnf, ids


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    source = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(source)
    actual = [full["full"][name] for name in full["names"]]
    receipt = (HERE / "result.json").read_bytes()
    prior = json.loads(receipt)
    assert prior["corpus_sha256"] == sha(source)
    cases = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        trace = next(p for p in prior["controls"] if p[0] == framing and p[2] == list(PAIR))
        plant, coordinate = trace[4:6]
        formula, pool = build(plant)
        with Cadical195(bootstrap_with=formula.clauses) as solver:
            assert solver.solve(assumptions=[pool.id(("symbol", c, x)) for c, x in enumerate(coordinate)])
        cnf, _ = build([line[skip:] for line in actual])
        formula_path = HERE / (framing + ".cnf")
        proof_path = HERE / (framing + ".drat")
        cnf.to_file(str(formula_path))
        with Cadical195(bootstrap_with=cnf.clauses, with_proof=True) as solver:
            solver.conf_budget(200000)
            proven = solver.solve_limited()
            proof = solver.get_proof() if proven is False else None
        checked = False
        log = ""
        if proof:
            proof_path.write_text("\n".join(proof) + "\n", encoding="ascii")
            check = subprocess.run([str(TRIM), str(formula_path), str(proof_path)],
                                   capture_output=True, text=True, timeout=90)
            log = check.stdout + check.stderr
            checked = "s VERIFIED" in log and "s NOT VERIFIED" not in log
        cases[framing] = {"standing": proven, "checked": checked, "verifier": log,
                          "cnf_sha256": sha(formula_path.read_bytes()),
                          "proof_sha256": sha(proof_path.read_bytes()) if checked else None,
                          "variables": cnf.nv, "clauses": len(cnf.clauses)}
        print(framing, proven, checked, cnf.nv, len(cnf.clauses), flush=True)
    output = {"corpus_sha256": sha(source), "source_sha256": sha(Path(__file__).read_bytes()),
              "inputs_sha256": sha(receipt), "checker_sha256": sha(TRIM.read_bytes()),
              "coordinates": "zero-based, header-inclusive, half-open", "cases": cases,
              "prior_exposure": True}
    (HERE / "proofs.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
