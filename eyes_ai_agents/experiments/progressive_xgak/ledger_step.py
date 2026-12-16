"""Append one ledger row and update the ledger hash in SHA256SUMS.txt."""
import csv
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "ledger.csv"
MANIFEST = ROOT / "SHA256SUMS.txt"


def main():
    if len(sys.argv) != 7:
        raise SystemExit(
            "usage: ledger_step.py ID question status scope evidence revisit"
        )
    row_id, question, status, scope, evidence, revisit = sys.argv[1:]
    if status not in {
        "OBSERVED", "COMPATIBLE", "FAILED_EXTENSION", "INVALID_TEST",
        "UNRESOLVED", "REPORTED_UNAUDITED",
    }:
        raise SystemExit("invalid status")
    with LEDGER.open(encoding="utf-8", newline="") as f:
        ids = {r["id"] for r in csv.DictReader(f)}
    if row_id in ids:
        raise SystemExit(f"duplicate id: {row_id}")
    evidence_path = ROOT / evidence
    if not evidence_path.is_file():
        raise SystemExit(f"evidence missing: {evidence}")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([row_id, question, status, scope, evidence, revisit])
    data = LEDGER.read_bytes()
    if data and not data.endswith(b"\n"):
        data += b"\n"
    data += buf.getvalue().encode("utf-8")
    LEDGER.write_bytes(data)

    digest = hashlib.sha256(data).hexdigest()
    lines = MANIFEST.read_text(encoding="utf-8").splitlines(keepends=True)
    replaced = False
    for i, line in enumerate(lines):
        if line.rstrip("\r\n").endswith("  ledger.csv"):
            lines[i] = f"{digest}  ledger.csv\n"
            replaced = True
            break
    if not replaced:
        raise SystemExit("ledger.csv not found in manifest")
    MANIFEST.write_text("".join(lines), encoding="utf-8")
    print(f"appended {row_id}; ledger_sha256={digest}")


if __name__ == "__main__":
    main()
