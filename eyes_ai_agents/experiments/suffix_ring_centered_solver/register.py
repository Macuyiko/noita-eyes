import csv
import hashlib
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    audit_bytes = (HERE/"audit.json").read_bytes()
    audit = json.loads(audit_bytes)
    receipt_bytes = (HERE/"verified_receipt.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    assert audit["status"]=="PASS" and receipt["status"]=="VERIFIED_DRAT_UNSAT"
    assert audit["result_sha256"]==sha((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"]==sha((HERE/"check.py").read_bytes())
    report = json.loads((HERE/"proof_result.json").read_bytes())
    for path,digest in report["hashes"].items():
        assert sha((ROOT/path).read_bytes())==digest
    for f,h in [("proof_target.drat","proof"),("proof_target_header_fixed.cnf","fixed_cnf"),
                ("proof_target.cnf","old_cnf"),("proof_target_header_fixed.log","verifier_log")]:
        assert receipt[h+"_sha256"]==sha((HERE/f).read_bytes())
    original_header,body = (HERE/"proof_target.cnf").read_bytes().split(b"\n",1)
    fixed_header,copy = (HERE/"proof_target_header_fixed.cnf").read_bytes().split(b"\n",1)
    assert original_header!=fixed_header and body==copy and sha(body)==receipt["unchanged_clause_body_sha256"]
    assert "s VERIFIED" in (HERE/"proof_target_header_fixed.log").read_text()
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    original,pins = ledger.read_bytes(),manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N929,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(original)
    row = [
        "N930","Verified joint N927 shared-ring exclusion using centered residues","OBSERVED",
        "EXACT conditional scope one83 circle, older-origin skip-newer jump modulo82, all82 inputs, "
        "raw0 external and raw1:3 warmup, H1/H2/H3 trimmed96 ties. Full1036. Entailed N92927 residue bounds "
        "and N928 rotation/reflection gauge. New centered residue CP16 controls both UNKNOWN30s "
        "(known-key clones SAT), target INFEASIBLE1.680s after search0.79s. Separately frozen independent "
        "original modulo82 9-bit Z3/Glucose4 CNF UNSAT3.13s, both pinned controls SAT. DRAT-trim verifies "
        "362292 unchanged clauses after header-only correction69937->196781 sparse IDs; no solve rerun. "
        "No family, alternate policy or plaintext conclusion. All exposed raw0/header-inclusive/half-open. "
        "Proof receipt SHA256="+sha(receipt_bytes)+" Audit SHA256="+sha(audit_bytes),
        "experiments/suffix_ring_centered_solver/RESULTS.md",
        "Certified exclusion needs all tested assumptions jointly. Individual alignments or other mechanisms remain open."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    updated = original+stream.getvalue().encode()
    h = sha(updated)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,blob in [(ledger,updated),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        stage = HERE/(path.name+".staged")
        stage.write_bytes(blob)
        stage.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=sha(audit_bytes),
        receipt_sha256=sha(receipt_bytes),report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
