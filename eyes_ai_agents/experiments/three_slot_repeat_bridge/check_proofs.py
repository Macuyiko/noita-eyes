import hashlib
import json
import subprocess

from prove import CHECKER, HERE, ROOT, encode, read, sha


if __name__ == "__main__":
    evidence = HERE / "proofs.json"
    result = read(evidence)
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    corpus = read(ROOT / "data/corpus.json")["full"]
    body = corpus["E2"][3:]
    assert len(body) == 115 and sum(map(len, corpus.values())) == 1036
    recipe = read(HERE.parent / "three_slot_three_attachments/witness.json")["recipe"]
    receipt = {"status": "PASS", "previous_audit_sha256": sha(HERE / "audit.json"),
               "result_sha256": sha(evidence), "proofs": {}}
    for tag, counts in (("fixed", recipe), ("unlimited", [0] + [s for s in range(3) for _ in body])):
        item = result[tag]
        assert item["status"] == "VERIFIED_UNSAT"
        for name, digest in item["files"].items():
            assert sha(HERE / name) == digest
        top, clauses, _, _ = encode(body, counts, None)
        assert top == item["variables"] and len(clauses) == item["clauses"]
        cnf, drat = (HERE / ("proof_" + tag + suffix) for suffix in (".cnf", ".drat"))
        fresh = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
        for clause in clauses:
            fresh.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        assert fresh.hexdigest() == sha(cnf)
        proc = subprocess.run([str(CHECKER), str(cnf), str(drat), "-I", "-w", "-t", "60"],
                              capture_output=True, timeout=75)
        assert proc.returncode == 0 and b"s VERIFIED" in proc.stdout
        log = HERE / ("proof_" + tag + ".recheck.log")
        log.write_bytes(proc.stdout + proc.stderr)
        receipt["proofs"][tag] = {"verified": True, "variables": top, "clauses": len(clauses),
                                  "recheck_sha256": sha(log)}
    (HERE / "audit_proofs.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
