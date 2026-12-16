import json
import re
import subprocess
import time

from run import CASES, HERE, IMAGE, ROOT, read, sha


if __name__ == "__main__":
    first = HERE / "result.json"
    original = read(first)
    initial = original["cases"]["actual"]
    assert initial["exit"] is None
    for path, digest in original["hashes"].items():
        assert sha(ROOT / path) == digest
    old_log = (HERE / "actual.log").read_text()
    cpu_trace = [float(x) for x in re.findall(r"^c\s+[A-Za-z0-9#]\s+([\d.]+)\s+\d+", old_log, re.M)]
    assert cpu_trace and cpu_trace[-1] < initial["seconds"] / 2
    name = "eyes-staged-lrat-path-tt-v2"
    cmd = ["docker", "run", "--name", name, "--cpus=1", "--memory=16g",
           "--mount", f"type=bind,source={CASES},target=/cases,readonly",
           "--mount", f"type=bind,source={HERE},target=/out,readonly",
           "--entrypoint", "/bin/sh", IMAGE, "/out/staged.sh"]
    log = HERE / "staged.log"
    started = time.monotonic()
    with log.open("xb") as stream:
        try:
            proc = subprocess.run(cmd, timeout=320, stdout=stream, stderr=subprocess.STDOUT)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    data = log.read_text(encoding="utf-8")
    assert sha(CASES / "path_TT_eyes.cnf") + "  /tmp/path-tt.cnf" in data
    has_proof = re.search(r"(?m)^([0-9a-f]{64})  /tmp/path-tt.lrat$", data)
    refs = [first, log, HERE / "STAGED_PLAN.md", HERE / "staged.sh", HERE / "staged.py",
            CASES / "path_TT_eyes.cnf"]
    if has_proof:
        exported = HERE / "path-tt-staged.lrat"
        subprocess.run(["docker", "cp", name + ":/tmp/path-tt.lrat", str(exported)],
                       timeout=150, check=True, capture_output=True)
        assert sha(exported) == has_proof[1]
        refs.append(exported)
    proven = code == 20 and "s VERIFIED" in data and "solve_exit 20" in data and bool(has_proof)
    status = "VERIFIED_UNSAT" if proven else "UNRESOLVED"
    receipt = {"status": status, "exit": code, "seconds": time.monotonic() - started,
               "initial_last_cpu_seconds": cpu_trace[-1], "command": cmd,
               "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}}
    (HERE / "staged.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(status, round(receipt["seconds"], 2), flush=True)
