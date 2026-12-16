import hashlib
import json
import subprocess
import time

from run import CHECKER, CORPUS, HERE, ROOT, WINDOW, encode, read, sha


if __name__ == "__main__":
    source = HERE / "initial"
    cnf, drat = source / "star.cnf", source / "star.drat"
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    top, clauses, _, _ = encode(rows["E2"][3:118], [0, 0, 0], WINDOW, 38)
    digest = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
    for c in clauses:
        digest.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
    assert digest.hexdigest() == sha(cnf)
    print("Regenerated capped star clause hash", digest.hexdigest(), flush=True)
    del clauses
    args = [str(CHECKER), str(cnf), str(drat), "-I", "-w", "-t", "300"]
    log = source / "star.long.verify.log"
    started = time.monotonic()
    with log.open("xb") as stream:
        try:
            p = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, timeout=330)
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = None
    contents = log.read_bytes()
    status = "VERIFIED_UNSAT" if code == 0 and b"s VERIFIED" in contents else "UNRESOLVED"
    refs = (CORPUS, CHECKER, cnf, drat, log, HERE / "encode.py", HERE / "STAR_PROOF_PLAN.md")
    outcome = {"status": status, "seconds": time.monotonic() - started, "checker_exit": code,
               "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}}
    (HERE / "initial_proof.json").write_text(json.dumps(outcome, indent=2) + "\n", encoding="utf-8")
    print(status, round(outcome["seconds"], 2), flush=True)
