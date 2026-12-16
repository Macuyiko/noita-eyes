import json
import subprocess
import sys
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_tied_recovery"
sys.path.insert(0, str(PREV))

from boolean import encode, recover
from check import check_set, read, sha


CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"


def solve(tag, body, recipe, pinned=None):
    variables, clauses, kinds, arcs = encode(body, recipe, pinned)
    start = time.monotonic()
    deadline = start + 75
    with Solver(name="g4", bootstrap_with=clauses, with_proof=True) as solver:
        answer = None
        while answer is None and time.monotonic() < deadline:
            solver.conf_budget(2000)
            answer = solver.solve_limited()
        row = {"status": "UNKNOWN", "variables": variables, "clauses": len(clauses),
               "seconds": time.monotonic() - start, "stats": solver.accum_stats()}
        if answer is True:
            row["status"] = "SAT"
            assignment = set(solver.get_model())
            assert all(assignment.intersection(clause) for clause in clauses)
            if pinned is not None or len(recipe) == 41:
                panel = recover(body, recipe, assignment, kinds, arcs)
                row["replay"] = check_set({"E2": panel}, recipe, {"E2": body}, [0])
            print(tag, row["status"], round(row["seconds"], 2), flush=True)
            return row
        if answer is not False:
            print(tag, row["status"], round(row["seconds"], 2), flush=True)
            return row
        proof = solver.get_proof() or []
    dimacs, drat, log = (HERE / (tag + suffix) for suffix in (".cnf", ".drat", ".verify.log"))
    with dimacs.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {variables} {len(clauses)}\n")
        out.writelines(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
    if not proof or proof[-1].strip() != "0":
        proof.append("0")
    with drat.open("x", encoding="ascii", newline="\n") as out:
        out.write("\n".join(proof) + "\n")
    checked = subprocess.run([str(CHECKER), str(dimacs), str(drat), "-I", "-w", "-t", "60"],
                             capture_output=True, timeout=75)
    log.write_bytes(checked.stdout + checked.stderr)
    row["status"] = ("VERIFIED_UNSAT" if checked.returncode == 0 and b"s VERIFIED" in checked.stdout
                     else "UNVERIFIED")
    row["files"] = {p.name: sha(p) for p in (dimacs, drat, log)}
    print(tag, row["status"], round(row["seconds"], 2), flush=True)
    return row


def main():
    baseline = HERE / "result.json"
    assert read(baseline)["eyes"]["status"] == "INFEASIBLE"
    plant = read(PREV / "result.json")["cases"][0]["source"]
    recipe_file = HERE.parent / "three_slot_three_attachments/witness.json"
    recipe = read(recipe_file)["recipe"]
    corpus = ROOT / "data/corpus.json"
    rows = read(corpus)["full"]
    assert sum(map(len, rows.values())) == 1036
    body = rows["E2"][3:]
    pinned = solve("proof_pinned", plant["bodies"]["E2"], recipe, plant["words"]["E2"])
    assert pinned["status"] == "SAT" and pinned["replay"]["ties"] == 30
    refs = (baseline, PREV / "result.json", PREV / "boolean.py", PREV / "audit_boolean.json",
            recipe_file, corpus, CHECKER, HERE / "PROOF_PLAN.md", Path(__file__))
    result = {"hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}, "pinned": pinned}
    result["fixed"] = solve("proof_fixed", body, recipe)
    no_limits = [0] + [s for s in range(3) for _ in body]
    result["unlimited"] = solve("proof_unlimited", body, no_limits)
    (HERE / "proofs.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
