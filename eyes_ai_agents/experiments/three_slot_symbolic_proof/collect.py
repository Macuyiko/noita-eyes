import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_symbolic_backbone"
TOOLS = HERE.parent / "three_slot_lrat"
sys.path.insert(0, str(PREV))

import run as symbolic


IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"
NAME = "eyes-symbolic-four-lrat"


if __name__ == "__main__":
    prior = symbolic.read(PREV / "audit.json")
    assert prior["status"] == "PASS" and prior["cases"]["pinned"]["replay"]["ties"] == 30
    actual = symbolic.read(PREV / "result.json")["eyes"]
    formula = HERE / "eyes.cnf"
    digest = symbolic.sha(formula)
    assert digest == actual["files"]["eyes.cnf"] == symbolic.sha(PREV / "eyes.cnf")
    check = symbolic.read(TOOLS / "audit.json")
    assert check["status"] == "PASS" and check["proven"]
    state = json.loads(subprocess.check_output(["docker", "inspect", NAME, "--format", "{{json .State}}"], text=True))
    assert state["Status"] == "exited" and not state["OOMKilled"]
    log = HERE / "native.log"
    text = log.read_text(encoding="utf-8-sig")
    assert digest + "  /tmp/case.cnf" in text
    output = {"status": "UNRESOLVED", "docker": state,
              "markers": re.findall(r"^s (\w+)\s*$", text, re.M)}
    refs = [formula, log, HERE / "PLAN.md", HERE / "worker.sh", Path(__file__),
            PREV / "audit.json", PREV / "result.json", symbolic.CORPUS, TOOLS / "audit.json"]
    if state["ExitCode"] == 20:
        assert output["markers"] == ["UNSATISFIABLE", "VERIFIED", "VERIFIED"]
        raw = re.search(r"(?m)^([a-f0-9]{64})  /tmp/cert.lrat$", text)[1]
        compressed = re.search(r"(?m)^([a-f0-9]{64})  /tmp/cert.lrat.gz$", text)[1]
        proof = HERE / "eyes.lrat.gz"
        subprocess.run(["docker", "cp", NAME + ":/tmp/cert.lrat.gz", str(proof)], check=True, timeout=150)
        assert symbolic.sha(proof) == compressed
        with gzip.open(proof, "rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == raw
        cmd = ('cp /in/eyes.cnf /tmp/proof.cnf && gzip -cd /in/eyes.lrat.gz > /tmp/proof.lrat '
               '&& sha256sum /tmp/proof.cnf /tmp/proof.lrat && /tools/lrat-trim /tmp/proof.cnf /tmp/proof.lrat')
        options = ["docker", "run", "--rm", "--cpus=1", "--memory=16g",
                   "--mount", f"type=bind,source={HERE},target=/in,readonly",
                   "--mount", f"type=bind,source={TOOLS},target=/tools,readonly",
                   "--entrypoint", "/bin/sh", IMAGE, "-c", cmd]
        recheck = subprocess.run(options, capture_output=True, timeout=80)
        assert recheck.returncode == 20 and b"s VERIFIED" in recheck.stdout
        assert (digest + "  /tmp/proof.cnf").encode() in recheck.stdout
        assert (raw + "  /tmp/proof.lrat").encode() in recheck.stdout
        resultlog = HERE / "recheck.log"
        resultlog.write_bytes(recheck.stdout + recheck.stderr)
        refs += [proof, resultlog]
        output["status"] = "VERIFIED_UNSAT"
    elif state["ExitCode"] == 10:
        body = symbolic.read(symbolic.CORPUS)["full"]["E2"][3:118]
        n, clauses, types, arcs, flags = symbolic.encode(body, 4, symbolic.WINDOW, 37)
        model = {int(x) for line in text.splitlines() if line.startswith("v ")
                 for x in line[2:].split()} - {0}
        assert len(model) == n and all(model.intersection(c) for c in clauses)
        output["witness"] = symbolic.recover(body, flags, types, arcs, model)
        symbolic.verify(output["witness"], body)
        output["status"] = "SAT"
    else:
        assert state["ExitCode"] in (0, 124, 137, 143) or "solve_exit 20" in text
    output["hashes"] = {p.relative_to(ROOT).as_posix(): symbolic.sha(p) for p in refs}
    (HERE / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(output["status"], state["ExitCode"], flush=True)
