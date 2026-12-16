import json
import subprocess
import time

from pilot import HERE, ROOT, onehot


IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"


if __name__ == "__main__":
    previous = HERE / "proof.json"
    data = onehot.read(previous)
    for path, digest in data["hashes"].items():
        assert onehot.sha(ROOT / path) == digest
    trace = HERE / "edge_H_proof.drat"
    with trace.open("rb") as stream:
        mark = stream.read(2_000_000).index(b"\x1a")
    assert mark == 1738737
    assert b"read 1738739 bytes" in (HERE / "proof_checker.log").read_bytes()
    name = "eyes-check-three-parent-edge-proof"
    args = ["docker", "run", "--rm", "--name", name, "--cpus=1", "--memory=24g",
            "--mount", f"type=bind,source={HERE},target=/in,readonly", "--entrypoint", "/opt/drat-trim",
            IMAGE, "/in/eyes.cnf", "/in/edge_H_proof.drat", "-t", "180"]
    log = HERE / "proof_checker_linux.log"
    t = time.monotonic()
    with log.open("xb") as stream:
        try:
            proc = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, timeout=210)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    tested = log.read_bytes()
    status = "VERIFIED_UNSAT" if code == 0 and b"s VERIFIED" in tested else "UNRESOLVED"
    refs = (previous, log, trace, HERE / "eyes.cnf", HERE / "BINARY_CHECK_PLAN.md", HERE / "check_linux.py")
    row = {"status": status, "code": code, "seconds": time.monotonic() - t, "command": args,
           "first_dos_eof_offset": mark, "hashes": {p.relative_to(ROOT).as_posix(): onehot.sha(p) for p in refs}}
    (HERE / "proof_linux.json").write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
    print(status, round(row["seconds"], 2), flush=True)
