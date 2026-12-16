import gzip
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

from catalogue import HERE, IMAGE, ROOT, TOOLS, bit_formula, bit_hash, onehot, replay


def audit_arm(task):
    tag, run, body, chart = task
    assert run == onehot.read(HERE / (tag + ".json"))
    formula, log = HERE / (tag + ".cnf"), HERE / (tag + ".log")
    assert onehot.sha(formula) == run["formula_sha256"]
    assert onehot.sha(log) == run["log_sha256"]
    top, cnf, _, _ = bit_formula(body, chart, onehot.WINDOW, 38)
    assert bit_hash(top, cnf) == run["formula_sha256"]
    del cnf
    state = {"status": run["status"], "native_exit": run["exit"], "seconds": run["seconds"]}
    if run["status"] == "SAT":
        replay.verify(run["witness"], body, chart)
        state["verified_replay"] = {"cells": 115, "ties": 30}
    elif run["status"] == "VERIFIED_UNSAT":
        proof = HERE / (tag + ".lrat.gz")
        assert onehot.sha(proof) == run["proof"]["gzip_sha256"]
        with gzip.open(proof, "rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == run["proof"]["raw_sha256"]
        shell = ('set -e; cp "/in/$1.cnf" /tmp/case.cnf; '
                 'gzip -cd "/in/$1.lrat.gz" > /tmp/case.lrat; '
                 'sha256sum /tmp/case.cnf /tmp/case.lrat; /tools/lrat-trim /tmp/case.cnf /tmp/case.lrat')
        options = ["docker", "run", "--rm", "--cpus=1", "--memory=12g",
                   "--mount", f"type=bind,source={HERE},target=/in,readonly",
                   "--mount", f"type=bind,source={TOOLS},target=/tools,readonly",
                   "--entrypoint", "/bin/sh", IMAGE, "-c", shell, "audit", tag]
        result = subprocess.run(options, timeout=65, capture_output=True)
        assert result.returncode == 20 and b"s VERIFIED" in result.stdout
        assert (run["formula_sha256"] + "  /tmp/case.cnf") in result.stdout.decode()
        assert (run["proof"]["raw_sha256"] + "  /tmp/case.lrat") in result.stdout.decode()
        recheck = HERE / (tag + ".recheck.log")
        recheck.write_bytes(result.stdout + result.stderr)
        state["recheck_sha256"] = onehot.sha(recheck)
    else:
        assert run["status"] == "UNRESOLVED"
    print(tag, state["status"], flush=True)
    return tag, state


if __name__ == "__main__":
    path = HERE / "result.json"
    data = onehot.read(path)
    for name, digest in data["hashes"].items():
        assert onehot.sha(ROOT / name) == digest
    rows = onehot.read(onehot.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    order = [(tag, data["cases"][tag], rows["E2"][3:118], chart)
             for tag, chart in onehot.BACKBONES if tag not in ("star", "path_TT")]
    assert len(order) == len(data["cases"]) == 8
    with ThreadPoolExecutor(max_workers=4) as workers:
        states = dict(workers.map(audit_arm, order))
    record = {"status": "PASS", "result_sha256": onehot.sha(path), "cases": states}
    (HERE / "audit.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
