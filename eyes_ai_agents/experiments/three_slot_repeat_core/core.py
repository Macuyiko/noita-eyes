import hashlib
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

import boolean
from check import check_set, read, sha


CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"
CORPUS = ROOT / "data/corpus.json"
RECIPE = HERE.parent / "three_slot_three_attachments/witness.json"


def solve(tag, ct, region, ties, proof=False, known=None, recipe=None):
    start, stop = region
    shift, length = ties
    original = boolean.WINDOWS
    boolean.WINDOWS = ((("E2", 44 + shift - start), ("E2", 79 + shift - start), length),)
    body = ct[start:stop]
    if recipe is None:
        recipe = [0] + [s for s in range(3) for _ in body]
    try:
        top, clauses, kinds, arcs = boolean.encode(body, recipe, known)
    finally:
        boolean.WINDOWS = original
    tick = time.monotonic()
    with Solver(name="g4", bootstrap_with=clauses, with_proof=proof) as solver:
        answer = None
        while answer is None and time.monotonic() - tick < (60 if proof else 2):
            solver.conf_budget(500)
            answer = solver.solve_limited()
        row = {"region": region, "ties": ties, "status": ("SAT" if answer is True
               else "UNSAT" if answer is False else "UNKNOWN"),
               "clauses": len(clauses), "variables": top, "seconds": time.monotonic() - tick}
        if answer is True:
            model = set(solver.get_model())
            assert all(model.intersection(c) for c in clauses)
            row["positive_sha256"] = hashlib.sha256(" ".join(map(str, sorted(model))).encode()).hexdigest()
            if known is not None:
                panel = boolean.recover(body, recipe, model, kinds, arcs)
                row["replay"] = check_set({"E2": panel}, recipe, {"E2": body}, [0])
        if not proof or answer is not False:
            return row
        trace = solver.get_proof() or []
    dimacs, drat, log = (HERE / (tag + ext) for ext in (".cnf", ".drat", ".verify.log"))
    with dimacs.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {top} {len(clauses)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    if not trace or trace[-1].strip() != "0":
        trace.append("0")
    with drat.open("x", encoding="ascii", newline="\n") as out:
        out.write("\n".join(trace) + "\n")
    checked = subprocess.run([str(CHECKER), str(dimacs), str(drat), "-I", "-w", "-t", "60"],
                             capture_output=True, timeout=75)
    log.write_bytes(checked.stdout + checked.stderr)
    assert checked.returncode == 0 and b"s VERIFIED" in checked.stdout
    row["status"] = "VERIFIED_UNSAT"
    row["files"] = {p.name: sha(p) for p in (dimacs, drat, log)}
    return row


def main():
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    ct = rows["E2"]
    corpus_region = (3, len(ct))
    previous = PREV / "result.json"
    prior = HERE.parent / "three_slot_repeat_bridge/audit_proofs.json"
    truth = read(previous)["cases"][0]["source"]
    recipe = read(RECIPE)["recipe"]
    pinned = solve("control", [None] * 3 + truth["bodies"]["E2"], corpus_region, (0, 30),
                   known=truth["words"]["E2"], recipe=recipe)
    assert pinned["status"] == "SAT" and pinned["replay"]["ties"] == 30
    negative = solve("untied", ct, corpus_region, (0, 0))
    assert negative["status"] == "SAT"
    paths = (CORPUS, RECIPE, previous, prior, CHECKER, PREV / "boolean.py", Path(__file__), HERE / "PLAN.md")
    result = {"hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
              "pinned": pinned, "untied": negative, "trials": [], "flanks": []}
    cache = {}

    def test(region, ties):
        key = region, ties
        if key not in cache:
            cache[key] = solve("", ct, region, ties)
        return cache[key]

    for length in range(1, 31):
        for shift in range(31 - length):
            trial = test(corpus_region, (shift, length))
            result["trials"].append(trial)
            if len(result["trials"]) % 10 == 0 or trial["status"] == "UNSAT":
                print("discovery", len(result["trials"]), shift, length, trial["status"], flush=True)
            if trial["status"] == "UNSAT" and length > 1:
                result["selected"] = trial
                break
            if len(result["trials"]) == 126:
                break
        if length == 1:
            first = next((row for row in result["trials"] if row["status"] == "UNSAT"), None)
            if first:
                result["selected"] = first
        if "selected" in result or len(result["trials"]) == 126:
            break
    if "selected" in result:
        ties = result["selected"]["ties"]
        result["full_proof"] = solve("full", ct, corpus_region, ties, proof=True)
        shift, length = ties
        begin, end = corpus_region
        low, high = 76 + shift + length - 1, end
        while low + 1 < high:
            mid = (low + high) // 2
            trial = test((begin, mid), ties)
            result["flanks"].append(trial)
            if trial["status"] == "UNKNOWN":
                break
            if trial["status"] == "UNSAT":
                high = mid
            else:
                low = mid
        end = high
        low, high = begin, 42 + shift
        while low + 1 < high:
            mid = (low + high) // 2
            trial = test((mid, end), ties)
            result["flanks"].append(trial)
            if trial["status"] == "UNKNOWN":
                break
            if trial["status"] == "UNSAT":
                low = mid
            else:
                high = mid
        begin = low
        trims = ((begin + 1, end), (begin, end - 1))
        result["one_cell_trims"] = [test(r, ties) for r in trims
                                    if r[0] <= 41 + shift and r[1] >= 76 + shift + length]
        result["local_proof"] = solve("local", ct, (begin, end), ties, proof=True)
        print("certificates", result["full_proof"]["status"], result["local_proof"]["status"],
              (begin, end), ties, flush=True)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
