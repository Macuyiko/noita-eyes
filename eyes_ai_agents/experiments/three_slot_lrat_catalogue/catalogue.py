import gzip
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINARY = HERE.parent / "three_slot_binary_times"
CATALOGUE = HERE.parent / "three_slot_binary_catalogue"
TOOLS = HERE.parent / "three_slot_lrat"
sys.path.insert(0, str(BINARY))

from pilot import PREVIOUS, bit_formula, onehot


IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"
spec = importlib.util.spec_from_file_location("three_parent_replay", PREVIOUS / "check.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


def bit_hash(nv, cnf):
    saved = hashlib.sha256(f"p cnf {nv} {len(cnf)}\n".encode("ascii"))
    for c in cnf:
        saved.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
    return saved.hexdigest()


def arm(task):
    tag, chart, ct, control, expected = task
    nv, cnf, state, edges = bit_formula(ct, chart, onehot.WINDOW, 38)
    formula = HERE / (tag + ".cnf")
    with formula.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {nv} {len(cnf)}\n")
        out.writelines(" ".join(map(str, row)) + " 0\n" for row in cnf)
    digest = onehot.sha(formula)
    if expected:
        assert digest == expected
    planted_body = control["body"]
    replay.verify(control["witness"], planted_body, chart)
    known_nv, known_cnf, _, _ = bit_formula(planted_body, control["recipe"], onehot.WINDOW, 38, control["word"])
    assert bit_hash(known_nv, known_cnf) == control["pinned_digest"]
    del known_cnf
    container = "eyes-lrat-catalogue-" + tag.lower().replace("_", "-")
    cmd = ["docker", "run", "--name", container, "--cpus=1", "--memory=12g",
           "--mount", f"type=bind,source={HERE},target=/in,readonly",
           "--mount", f"type=bind,source={TOOLS},target=/tools,readonly",
           "--entrypoint", "/bin/sh", IMAGE, "/in/worker.sh", tag]
    log = HERE / (tag + ".log")
    start = time.monotonic()
    try:
        with log.open("xb") as stream:
            try:
                execution = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, timeout=285)
                code = execution.returncode
            except subprocess.TimeoutExpired:
                subprocess.run(["docker", "stop", "--time", "3", container],
                               capture_output=True, timeout=15)
                code = None
        data = log.read_text(encoding="utf-8")
        assert digest + "  /tmp/case.cnf" in data
        result = {"status": "UNRESOLVED", "exit": code, "command": cmd, "seconds": time.monotonic() - start,
                  "formula_sha256": digest, "log_sha256": onehot.sha(log), "expected_sha256": expected,
                  "known_pinned_sha256": control["pinned_digest"],
                  "native_markers": re.findall(r"^s (\w+)\s*$", data, re.M)}
        if code == 10:
            literals = {int(x) for row in data.splitlines() if row.startswith("v ")
                        for x in row[2:].split()} - {0}
            assert {abs(x) for x in literals} == set(range(1, nv + 1)) and len(literals) == nv
            assert all(literals.intersection(c) for c in cnf)
            result["witness"] = onehot.recover(ct, chart, state, edges, literals, onehot.WINDOW)
            replay.verify(result["witness"], ct, chart)
            result["status"] = "SAT"
        elif code == 20:
            assert result["native_markers"] == ["UNSATISFIABLE", "VERIFIED", "VERIFIED"]
            assert "trim_check_exit 20" in data
            raw = re.search(r"(?m)^([a-f0-9]{64})  /tmp/cert.lrat$", data)[1]
            zipped = re.search(r"(?m)^([a-f0-9]{64})  /tmp/cert.lrat.gz$", data)[1]
            proof = HERE / (tag + ".lrat.gz")
            subprocess.run(["docker", "cp", container + ":/tmp/cert.lrat.gz", str(proof)],
                           check=True, timeout=140, capture_output=True)
            assert onehot.sha(proof) == zipped
            with gzip.open(proof, "rb") as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == raw
            result["status"] = "VERIFIED_UNSAT"
            result["proof"] = {"raw_sha256": raw, "gzip_sha256": zipped, "size": proof.stat().st_size}
        else:
            assert code in (None, 0, 124, 137, 143) or "solve_exit 20" in data, (tag, code)
        (HERE / (tag + ".json")).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(tag, result["status"], round(result["seconds"], 2), flush=True)
        return result
    finally:
        subprocess.run(["docker", "rm", container], capture_output=True, timeout=15)


if __name__ == "__main__":
    published = onehot.read(TOOLS / "audit.json")
    assert published["status"] == "PASS" and published["proven"]
    tiny = onehot.read(TOOLS / "result.json")
    assert tiny["cases"]["tiny_check"]["markers"] == ["VERIFIED"]
    assert tiny["cases"]["tiny_wrong"]["exit"] == 1
    assert onehot.sha(TOOLS / "lrat-trim") == tiny["hashes"][(TOOLS / "lrat-trim").relative_to(ROOT).as_posix()]
    studio = onehot.read(CATALOGUE / "result.json")["cases"]
    archived = onehot.read(PREVIOUS / "result.json")["cases"]
    head = onehot.read(BINARY / "result.json")
    rows = onehot.read(onehot.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    order = []
    for tag, chart in onehot.BACKBONES:
        if tag in ("star", "path_TT"):
            continue
        known = head if tag == "edge_H" else studio[tag]
        assert known["pinned"]["status"] == "SATISFIABLE"
        names = "pinned.cnf" if tag == "edge_H" else tag + "_pinned.cnf"
        target_names = "eyes.cnf" if tag == "edge_H" else tag + "_eyes.cnf"
        expected = known.get("eyes", {}).get("files", {}).get(target_names)
        control = archived[tag]["source"] | {"witness": known["pinned"]["witness"],
                                           "pinned_digest": known["pinned"]["files"][names]}
        order.append((tag, chart, rows["E2"][3:118], control, expected))
    assert len(order) == 8
    pins = (onehot.CORPUS, HERE / "PLAN.md", HERE / "worker.sh", Path(__file__),
            BINARY / "result.json", BINARY / "encode_bits.py", CATALOGUE / "result.json", CATALOGUE / "audit.json",
            PREVIOUS / "result.json", TOOLS / "audit.json", TOOLS / "result.json", TOOLS / "lrat-trim")
    receipt = {"hashes": {p.relative_to(ROOT).as_posix(): onehot.sha(p) for p in pins}, "cases": {}}
    with ThreadPoolExecutor(max_workers=4) as executor:
        for (tag, *_), record in zip(order, executor.map(arm, order), strict=True):
            receipt["cases"][tag] = record
            (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
