import json
import subprocess
import time

from batch import HERE, PREV, ROOT, onehot


IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"


if __name__ == "__main__":
    record = PREV / "proof_linux.json"
    prior = onehot.read(record)
    assert prior["status"] == "UNRESOLVED"
    for file, digest in prior["hashes"].items():
        assert onehot.sha(ROOT / file) == digest
    name = "eyes-verify-retained-head-edge"
    options = ["docker", "run", "--rm", "--name", name, "--cpus=1", "--memory=24g",
               "--mount", f"type=bind,source={PREV},target=/in,readonly",
               "--entrypoint", "/opt/drat-trim", IMAGE, "/in/eyes.cnf", "/in/edge_H_proof.drat", "-t", "360"]
    log = HERE / "edge_check.log"
    began = time.monotonic()
    with log.open("xb") as stream:
        try:
            process = subprocess.run(options, stdout=stream, stderr=subprocess.STDOUT, timeout=390)
            code = process.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    status = "VERIFIED_UNSAT" if code == 0 and b"s VERIFIED" in log.read_bytes() else "UNRESOLVED"
    elapsed = time.monotonic() - began
    refs = (record, log, PREV / "eyes.cnf", PREV / "edge_H_proof.drat", HERE / "PLAN.md")
    receipt = {"status": status, "seconds": elapsed, "code": code, "command": options,
               "hashes": {p.relative_to(ROOT).as_posix(): onehot.sha(p) for p in refs}}
    (HERE / "edge_check.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("edge_H certificate", status, round(elapsed, 2), flush=True)
