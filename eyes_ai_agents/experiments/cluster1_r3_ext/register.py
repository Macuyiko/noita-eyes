"""Append ledger entry for experiments/cluster1_r3_ext and update SHA256SUMS.txt."""
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER = ROOT / "ledger.csv"
MANIFEST = ROOT / "SHA256SUMS.txt"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    before = LEDGER.read_bytes()
    manifest = MANIFEST.read_bytes()
    rows = list(csv.DictReader(io.StringIO(before.decode("utf-8"), newline="")))
    evidence = "experiments/cluster1_r3_ext/RESULTS.md"
    assert not any(r["evidence"] == evidence for r in rows), "already registered"
    new_id = "N" + str(1 + max(int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()))
    audit_sha = sha((HERE / "audit.json").read_bytes())
    res_sha = sha((HERE / "ext_result.json").read_bytes())
    scope = (
        "Full1036 loaded, exposed. Extended arbitrary-deck S_83 Cluster-1 (H5+W1S equal heads, all gaps free) "
        "screen across four R3 generalizations, 21646 rules total -> 21646/21646 NO, 0 SAT, 0 CAP (39.2m). "
        "Track A (j!=0, raw1 reset): 14581 rules (j=K-1 609 dense ops x3 forms K37 + canon K27 + all j=1..K-1 "
        "for 8 triggers). Track B (non-cyclic normal step A, raw1 reset): 3725 rules (reflections/affine/shifted "
        "dense shuffles). Track C2 (alternating 2-phase B0/B1, arbitrary raw25 fork deck): 2140 rules. "
        "Track C1 (24 concrete counter/word-length B(wlen) families, arbitrary raw25 fork deck, all 25 fork "
        "counters): 1200 rules. Calibration: 16 mini oracle (all 8 true SAT, 10 SAT replayed), 8/8 full plants "
        "exact fork+state recovery, 0/80 wrong-rule false positives. Invariance: 320/320 exact status+node match. "
        f"Native exhaustive search, not DRAT. ResultSHA256={res_sha} AuditSHA256={audit_sha}"
    )
    revisit = (
        "Scoped to tabulated 21646 rules and Cluster-1 H5+W1S equal-head / trigger-sync premises. Homophonic "
        "K>37/K=83 right-update models (R1), multi-character triggers, unlisted trigger maps, or non-R3 "
        "mechanisms remain open."
    )
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
        [new_id, "Arbitrary-deck S_83 Cluster-1 screen of 21646 extended R3 rules (j!=0, non-cyclic A, 2-phase, word-length)",
         "OBSERVED", scope, evidence, revisit]
    )
    assert before.endswith(b"\n")
    after = before + buf.getvalue().encode("utf-8")
    old_h, new_h = sha(before), sha(after)
    old_line = f"{old_h}  ledger.csv".encode("ascii")
    new_line = f"{new_h}  ledger.csv".encode("ascii")
    assert manifest.count(old_line) == 1, "ledger hash mismatch in manifest"
    assert LEDGER.read_bytes() == before and MANIFEST.read_bytes() == manifest, "concurrent edit"
    (HERE / "ledger_before.bin").write_bytes(before)
    (HERE / "manifest_before.bin").write_bytes(manifest)
    LEDGER.write_bytes(after)
    MANIFEST.write_bytes(manifest.replace(old_line, new_line))
    (HERE / "registration.json").write_text(json.dumps({
        "id": new_id,
        "ledger_sha256": new_h,
        "evidence_sha256": audit_sha,
        "report_sha256": sha((HERE / "RESULTS.md").read_bytes()),
    }, indent=2) + "\n", encoding="utf-8")
    print(new_id, new_h)


if __name__ == "__main__":
    main()
