import hashlib
import json
import subprocess

from distance import HERE, original


if __name__ == "__main__":
    result = HERE / "result.json"
    data = original.read(result)
    for p, digest in data["hashes"].items():
        assert original.sha(original.ROOT / p) == digest
    report = {"status": "PASS", "result_sha256": original.sha(result), "cases": {}}
    assert list(data["cases"]) == ["5", "6", "7", "8"]
    for k, case in data["cases"].items():
        row = case["open"]
        check = report["cases"][k] = {"status": row["status"]}
        if row["status"] != "VERIFIED_UNSAT":
            assert k == "8" and row["status"] == "UNKNOWN_OUTER"
            continue
        tag = k + "_open"
        for name, digest in row["files"].items():
            assert original.sha(HERE / name) == digest
        nv, clause, _, _, _ = original.encode(*original.inputs(tag))
        checksum = hashlib.sha256(f"p cnf {nv} {len(clause)}\n".encode("ascii"))
        for line in clause:
            checksum.update((" ".join(map(str, line)) + " 0\n").encode("ascii"))
        cnf, proof = (HERE / (tag + suffix) for suffix in (".cnf", ".drat"))
        assert checksum.hexdigest() == original.sha(cnf)
        checker = subprocess.run([str(original.CHECKER), str(cnf), str(proof), "-I", "-w", "-t", "120"],
                                 timeout=145, capture_output=True)
        assert checker.returncode == 0 and b"s VERIFIED" in checker.stdout
        log = HERE / (tag + ".recheck.log")
        log.write_bytes(checker.stdout + checker.stderr)
        check["recheck_sha256"] = original.sha(log)
        print(k, row["status"], flush=True)
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
