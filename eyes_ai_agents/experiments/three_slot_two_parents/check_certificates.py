import hashlib
import json
import subprocess

from certify import BACKBONES, CHECKER, CORPUS, HERE, ROOT, encode, read, sha


def main():
    results = {}
    head = HERE / "proof.json"
    remaining = HERE / "remaining_proofs.json"
    for file in (head, remaining):
        row = read(file)
        assert row["tiny"] == 312
        for path, digest in row["hashes"].items():
            assert sha(ROOT / path) == digest
        if file == head:
            assert row["pinned"]["status"] == row["local"]["status"] == "SAT"
            case = read(HERE / "result.json")["cases"]["head_chain"]
            assert hashlib.sha256(json.dumps(case, sort_keys=True).encode()).hexdigest() == row["head_cp_sha256"]
            results["head_chain"] = row["eyes"]
        else:
            for tag, case in row["cases"].items():
                assert case["pinned"]["status"] == case["local"]["status"] == "SAT"
                results[tag] = case["eyes"]
    assert set(results) == set(BACKBONES)
    audit_file = HERE / "audit_full_local.json"
    assert read(audit_file)["status"] == "PASS"
    receipt = {"status": "PASS", "head_sha256": sha(head), "remaining_sha256": sha(remaining),
               "cp_and_replay_audit_sha256": sha(audit_file), "proofs": {}}
    sequence = read(CORPUS)["full"]["E2"][3:118]
    for tag, chart in BACKBONES.items():
        item = results[tag]
        receipt["proofs"][tag] = {"status": item["status"]}
        if item["status"] != "VERIFIED_UNSAT":
            assert item["status"] in ("SAT", "UNKNOWN")
            continue
        for name, digest in item["files"].items():
            assert sha(HERE / name) == digest
        stem = "head_proof_full" if tag == "head_chain" else tag + "_proof_full"
        cnf = HERE / (stem + ".cnf")
        proof = HERE / (stem + ".drat")
        total, lines = encode(sequence, chart, (38, 73, 30), None)
        digest = hashlib.sha256(f"p cnf {total} {len(lines)}\n".encode("ascii"))
        for clause in lines:
            digest.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        assert total == item["vars"] and len(lines) == item["clauses"]
        assert digest.hexdigest() == sha(cnf)
        p = subprocess.run([str(CHECKER), str(cnf), str(proof), "-I", "-w", "-t", "60"],
                           timeout=75, capture_output=True)
        assert p.returncode == 0 and b"s VERIFIED" in p.stdout
        checked = HERE / (stem + ".recheck.log")
        checked.write_bytes(p.stdout + p.stderr)
        receipt["proofs"][tag].update(variables=total, clauses=len(lines), recheck_sha256=sha(checked))
    (HERE / "audit_certificates.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
