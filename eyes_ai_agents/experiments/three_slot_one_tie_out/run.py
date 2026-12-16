import hashlib
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

from pysat.solvers import Solver

from encode import encode, recover


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"
SOURCE = HERE.parent / "three_slot_tied_recovery/result.json"
WITNESS = HERE.parent / "three_slot_three_attachments/witness.json"
OBSTRUCTION = HERE.parent / "three_slot_repeat_core/audit.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def effective_runs(skip):
    return [(38, 73, skip), (39 + skip, 74 + skip, 29 - skip)]


def physical(word, recipe, deck):
    deck = deck[:]
    out = []
    for u in word:
        h, t, z = 2 * u + 1, 2 * u + 2, recipe[u]
        out.append(deck[h])
        deck[z], deck[t], deck[h] = deck[t], deck[h], deck[z]
    return out


def solve_worker(tag, body, recipe, runs, word=None):
    top, lines, kinds, arcs = encode(body, recipe, word, runs)
    start = time.monotonic()
    with Solver(name="g4", bootstrap_with=lines, with_proof=word is None) as solver:
        status = None
        while status is None and time.monotonic() - start < 35:
            solver.conf_budget(500)
            status = solver.solve_limited()
        receipt = {"status": "UNKNOWN", "variables": top, "clauses": len(lines),
                   "seconds": time.monotonic() - start, "stats": solver.accum_stats()}
        if status is True:
            model = set(solver.get_model())
            assert all(model.intersection(c) for c in lines)
            receipt["status"] = "SAT"
            if len(recipe) == 41:
                fit = recover(body, recipe, model, kinds, arcs)
                assert physical(fit["word"], recipe, fit["deck"]) == body
                for a, b, n in runs:
                    assert fit["word"][a:a + n] == fit["word"][b:b + n]
                receipt["witness"] = fit
        elif status is False:
            trace = solver.get_proof() or []
            dimacs = HERE / (tag + ".cnf")
            proof = HERE / (tag + ".drat")
            with dimacs.open("x", encoding="ascii", newline="\n") as stream:
                stream.write(f"p cnf {top} {len(lines)}\n")
                stream.writelines(" ".join(map(str, c)) + " 0\n" for c in lines)
            with proof.open("x", encoding="ascii", newline="\n") as stream:
                stream.write("\n".join(trace + ([] if trace[-1:] == ["0"] else ["0"])) + "\n")
            receipt["status"] = "TRACE"
            receipt["files"] = {p.name: sha(p) for p in (dimacs, proof)}
    (HERE / (tag + ".json")).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def inputs(tag):
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    ct = rows["E2"][3:118]
    recipe = read(WITNESS)["recipe"]
    if tag == "control":
        truth = read(SOURCE)["cases"][0]["source"]
        return truth["bodies"]["E2"], recipe, [(38, 73, 30)], truth["words"]["E2"]
    offset, scope = tag.split("_")
    assert offset in {"13", "14"} and scope in {"fixed", "open"}
    if scope == "open":
        recipe = [0] + [z for z in range(3) for _ in ct]
    return ct, recipe, effective_runs(int(offset)), None


def run(tag):
    path = HERE / (tag + ".json")
    # Use the base executable, with the environment's local site packages
    # explicitly on PYTHONPATH, to avoid a second virtualenv launcher.
    import os
    import pysat
    env = os.environ | {"PYTHONPATH": str(Path(pysat.__file__).resolve().parents[1])}
    try:
        proc = subprocess.run([sys._base_executable, "-B", str(Path(__file__)), tag],
                              timeout=45, env=env)
    except subprocess.TimeoutExpired:
        return {"status": "UNKNOWN_OUTER"}
    assert proc.returncode == 0 and path.exists(), (tag, proc.returncode)
    record = read(path)
    if record["status"] == "TRACE":
        body, recipe, runs, _ = inputs(tag)
        top, lines, _, _ = encode(body, recipe, None, runs)
        digest = hashlib.sha256(f"p cnf {top} {len(lines)}\n".encode("ascii"))
        for c in lines:
            digest.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
        cnf, trace, log = (HERE / (tag + suffix) for suffix in (".cnf", ".drat", ".log"))
        assert sha(cnf) == digest.hexdigest() == record["files"][cnf.name]
        assert sha(trace) == record["files"][trace.name]
        result = subprocess.run([str(CHECKER), str(cnf), str(trace), "-I", "-w", "-t", "80"],
                                timeout=95, capture_output=True)
        log.write_bytes(result.stdout + result.stderr)
        record["files"][log.name] = sha(log)
        record["status"] = ("VERIFIED_UNSAT" if result.returncode == 0 and b"s VERIFIED" in result.stdout
                            else "UNVERIFIED")
    print(tag, record["status"], flush=True)
    return record


def main():
    previous = read(OBSTRUCTION)
    assert previous["verified_proofs"]["full"]["ties"] == [13, 2]
    refs = (CORPUS, SOURCE, WITNESS, OBSTRUCTION, CHECKER, HERE / "PLAN.md", HERE / "encode.py", Path(__file__))
    out = {"hashes": {r.relative_to(ROOT).as_posix(): sha(r) for r in refs}, "cases": {}}
    out["control"] = run("control")
    assert out["control"]["status"] == "SAT"
    for offset in (13, 14):
        row = out["cases"][offset] = {"tie_removed_raw": [41 + offset, 76 + offset]}
        row["open"] = run(f"{offset}_open")
        if row["open"]["status"] == "SAT":
            row["fixed"] = run(f"{offset}_fixed")
        (HERE / "result.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        solve_worker(sys.argv[1], *inputs(sys.argv[1]))
    else:
        main()
