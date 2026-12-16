import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pysat
from pysat.solvers import Solver

from encode import encode, recover


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"
SOURCE = HERE.parent / "three_slot_tied_recovery/result.json"
WITNESS = HERE.parent / "three_slot_three_attachments/witness.json"
OBSTRUCTION = HERE.parent / "three_slot_one_tie_out/audit.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inputs(tag):
    corpus = read(CORPUS)["full"]
    assert sum(map(len, corpus.values())) == 1036
    body = corpus["E2"][3:118]
    recipe = read(WITNESS)["recipe"]
    if tag == "control":
        truth = read(SOURCE)["cases"][0]["source"]
        return truth["bodies"]["E2"], recipe, truth["words"]["E2"], 0
    budget, scope = tag.split("_")
    if scope == "open":
        recipe = [0] + [s for s in range(3) for _ in body]
    return body, recipe, None, int(budget)


def worker(tag):
    body, recipe, known, budget = inputs(tag)
    top, clauses, kinds, arcs, drop = encode(body, recipe, known, budget)
    started = time.monotonic()
    with Solver(name="g4", bootstrap_with=clauses, with_proof=known is None) as solver:
        answer = None
        while answer is None and time.monotonic() - started < 45:
            solver.conf_budget(500)
            answer = solver.solve_limited()
        row = {"status": "UNKNOWN", "variables": top, "clauses": len(clauses),
               "seconds": time.monotonic() - started, "stats": solver.accum_stats()}
        if answer is True:
            model = set(solver.get_model())
            assert all(model.intersection(c) for c in clauses)
            allowed = [i for i, lit in enumerate(drop) if lit in model]
            assert len(allowed) <= budget
            row.update(status="SAT", allowed_drops=allowed)
            if len(recipe) == 41:
                panel = recover(body, recipe, model, kinds, arcs)
                word = panel["word"]
                mismatch = [i for i in range(30) if word[38 + i] != word[73 + i]]
                assert set(mismatch) <= set(allowed)
                row.update(panel=panel, mismatch_offsets=mismatch)
        elif answer is False:
            trace = solver.get_proof() or []
            cnf, proof = (HERE / (tag + suffix) for suffix in (".cnf", ".drat"))
            with cnf.open("x", encoding="ascii", newline="\n") as out:
                out.write(f"p cnf {top} {len(clauses)}\n")
                out.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
            with proof.open("x", encoding="ascii", newline="\n") as out:
                out.write("\n".join(trace + ([] if trace[-1:] == ["0"] else ["0"])) + "\n")
            row.update(status="TRACE", files={p.name: sha(p) for p in (cnf, proof)})
    (HERE / (tag + ".json")).write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")


def trial(tag):
    env = os.environ | {"PYTHONPATH": str(Path(pysat.__file__).resolve().parents[1])}
    try:
        proc = subprocess.run([sys._base_executable, "-B", str(Path(__file__)), tag], timeout=60, env=env)
    except subprocess.TimeoutExpired:
        return {"status": "UNKNOWN_OUTER"}
    assert proc.returncode == 0
    row = read(HERE / (tag + ".json"))
    if row["status"] == "TRACE":
        top, clauses, _, _, _ = encode(*inputs(tag))
        digest = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
        for c in clauses:
            digest.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
        cnf, proof, log = (HERE / (tag + suffix) for suffix in (".cnf", ".drat", ".log"))
        assert digest.hexdigest() == sha(cnf) == row["files"][cnf.name]
        assert sha(proof) == row["files"][proof.name]
        with log.open("xb") as out:
            try:
                checked = subprocess.run([str(CHECKER), str(cnf), str(proof), "-I", "-w", "-t", "120"],
                                         timeout=145, stdout=out, stderr=subprocess.STDOUT)
                code = checked.returncode
            except subprocess.TimeoutExpired:
                code = None
        row["files"][log.name] = sha(log)
        row["status"] = "VERIFIED_UNSAT" if code == 0 and b"s VERIFIED" in log.read_bytes() else "UNVERIFIED"
    print(tag, row["status"], row.get("mismatch_offsets"), flush=True)
    return row


def main():
    check = read(OBSTRUCTION)
    assert check["status"] == "PASS" and set(check["proofs"]) == {"13", "14"}
    refs = (CORPUS, CHECKER, SOURCE, WITNESS, OBSTRUCTION, HERE / "encode.py", HERE / "PLAN.md", Path(__file__))
    result = {"hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}, "cases": {}}
    control = result["control"] = trial("control")
    assert control["status"] == "SAT" and control["mismatch_offsets"] == []
    for budget in (2, 3, 4):
        scope = result["cases"][budget] = {"open": trial(f"{budget}_open")}
        if scope["open"]["status"] == "SAT":
            scope["fixed"] = trial(f"{budget}_fixed")
        (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        if scope.get("fixed", {}).get("status") == "SAT" or scope["open"]["status"] not in {"SAT", "VERIFIED_UNSAT"}:
            break


if __name__ == "__main__":
    if len(sys.argv) == 2:
        worker(sys.argv[1])
    else:
        main()
