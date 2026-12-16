"""Append ledger entry for experiments/cluster1_r3_screen and update SHA256SUMS.txt."""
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
    evidence = "experiments/cluster1_r3_screen/RESULTS.md"
    assert not any(r["evidence"] == evidence for r in rows), "already registered"
    new_id = "N" + str(1 + max(int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()))
    audit_sha = sha((HERE / "audit.json").read_bytes())
    t1_sha = sha((HERE / "tier1_result.json").read_bytes())
    t2_sha = sha((HERE / "tier2_result.json").read_bytes())
    scope = (
        "Full1036 loaded, exposed. Arbitrary starting deck P0 in S_83, common raw1 body reset, "
        "single head-0 trigger R3 with ordinary rotation s, conditional on equal head words on H5 "
        "W1[29:57)~E2[34:62) and W1S W1[33:66)~W1[63:96) (all gaps free: 4/9/6 bits). "
        "Tier1: all 184 N1067 maximal-window settings (incl all 173 caps) + 237 extra N1048 all-82-stride K27 "
        "rules -> 421/421 NO, 0 SAT, 0 CAP (17.9s; identical rename). "
        "Tier2: 24226 all-1493-core K37 s37..46 (covers all K<=37) + 25761 dense-core K27 s27..56 + "
        "7708 incidental-no-double dense-core K37 s37..46 -> 57695/57695 NO, 0 SAT, 0 CAP (53.5m; "
        "510/510 exact status+node invariance). 40-rule fork-only no-opening/no-tail check 40/40 NO. "
        "Calibration: 24/24 tiny brute-force oracle exact; 4/4 arbitrary-deck plants exact fork recovery; "
        "0/80 wrong-rule false positives under P2 (64/80 under P1 H5 alone). Native exhaustive search, not DRAT. "
        f"Tier1SHA256={t1_sha} Tier2SHA256={t2_sha} AuditSHA256={audit_sha}"
    )
    revisit = (
        "Scoped to tabulated 58116 (K,s,B) rules with head-0 trigger, cyclic normal step, and exact H5+W1S "
        "head equalities. Multi-trigger/word-length triggers (R1/R2), homophones, unlisted triggers, or "
        "partial head disagreements inside H5/W1S remain open."
    )
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
        [new_id, "Arbitrary-deck S_83 Cluster-1 screen of 58116 compact R3 rules", "OBSERVED", scope, evidence, revisit]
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
