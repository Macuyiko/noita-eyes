import json
import re
import subprocess
import time

from pilot import HERE, ROOT, onehot


IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"
CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"


if __name__ == "__main__":
    cnf = HERE / "eyes.cnf"
    data = onehot.read(HERE / "result.json")
    assert data["eyes"]["status"] == "UNSATISFIABLE"
    assert onehot.sha(cnf) == data["eyes"]["files"][cnf.name]
    assert onehot.read(HERE / "audit.json")["status"] == "PASS"
    proof = HERE / "edge_H_proof.drat"
    name = "eyes-kissat-three-parent-edge-proof"
    args = ["docker", "run", "--rm", "--name", name, "--cpus=1", "--memory=16g",
            "--mount", f"type=bind,source={cnf},target=/case.cnf,readonly",
            "--mount", f"type=bind,source={HERE},target=/out", IMAGE,
            "--unsat", "--seed=0", "--time=90", "/case.cnf", "/out/" + proof.name]
    log = HERE / "proof_solver.log"
    t = time.monotonic()
    with log.open("xb") as stream:
        try:
            proc = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, timeout=110)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    labels = re.findall(r"^s (\w+)\s*$", log.read_text(encoding="utf-8"), re.M)
    row = {"command": args, "solver_exit": code, "solver_status": labels, "solver_seconds": time.monotonic() - t,
           "status": "UNRESOLVED"}
    refs = [cnf, log, CHECKER, HERE / "audit.json", HERE / "PROOF_PLAN.md", HERE / "proof.py"]
    print("standalone", labels, code, round(row["solver_seconds"], 2), flush=True)
    if code == 20 and labels == ["UNSATISFIABLE"]:
        check_log = HERE / "proof_checker.log"
        t = time.monotonic()
        with check_log.open("xb") as stream:
            try:
                proc = subprocess.run([str(CHECKER), str(cnf), str(proof), "-i", "-w", "-t", "180"],
                                      stdout=stream, stderr=subprocess.STDOUT, timeout=205)
                check_code = proc.returncode
            except subprocess.TimeoutExpired:
                check_code = None
        row["check_seconds"] = time.monotonic() - t
        row["checker_exit"] = check_code
        if check_code == 0 and b"s VERIFIED" in check_log.read_bytes():
            row["status"] = "VERIFIED_UNSAT"
        refs += [proof, check_log]
    row["hashes"] = {p.relative_to(ROOT).as_posix(): onehot.sha(p) for p in refs}
    (HERE / "proof.json").write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
    print(row["status"], flush=True)
