"""Append this experiment's ledger row and refresh the ledger hash in SHA256SUMS.txt.

Keeps byte copies of both files as they were, as earlier experiments do.
Refuses to run twice or if the next identifier is already taken.
"""
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER, MANIFEST = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    before = LEDGER.read_bytes()
    manifest = MANIFEST.read_bytes()
    text = before.decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(text, newline="")))
    assert not any(r["evidence"] == "experiments/letter_blind_enum/RESULTS.md" for r in rows), "already registered"
    numbers = [int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()]
    new_id = f"N{max(numbers) + 1}"
    result = json.loads((HERE / "result.json").read_text())
    audit_sha = digest((HERE / "audit.json").read_bytes())
    result_sha = digest((HERE / "result.json").read_bytes())
    scope = (
        "Full1036 loaded, exposed. One-trigger-slot letter-blind deck cipher, window [0,K), trigger slot free, "
        "action X or step-then-X or X-then-step over 30298 slot operations (1493 core). Zero full decodes: "
        "affine decks x all listed steps and named decks x all cuts x 83 strides, full list, K59, both framings; "
        "Park-Miller, MSVC, ANSI, Python MT seeded shuffles, seeds<2^20 K59 raw0-enciphered and seeds<2^18 K42 "
        "raw0-external, core list; every Park-Miller and LCG state and MT seeds<2^28, core list, K42, "
        "raw0-enciphered only. About 9.7e16 deck-step-action combinations; deepest prefix 87 cells. Relabelled "
        "control also zero (full-state tiers on first eighth). Engine equals literal enumeration on five truncated "
        "sets; 12 planted keys recovered with 232..234 held-out cells. MSVC random_shuffle loops from memory. "
        f"ResultSHA256={result_sha} AuditSHA256={audit_sha}"
    )
    revisit = (
        "Scoped to the listed decks, steps, actions, widths and framings. Hand-shuffled or unlisted decks, "
        "several trigger characters, counters, homophones, non-prefix windows and full-state seeded decks with "
        "raw 0 external remain open."
    )
    line = io.StringIO(newline="")
    csv.writer(line, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
        [new_id, "Enumerated compact letter-blind ciphers with structured and seeded starting decks", "OBSERVED",
         scope, "experiments/letter_blind_enum/RESULTS.md", revisit])
    assert before.endswith(b"\n")
    after = before + line.getvalue().encode("utf-8")
    old, new = digest(before), digest(after)
    assert manifest.count(old.encode()) == 1, "ledger hash not found in manifest"
    (HERE / "ledger_before.bin").write_bytes(before)
    (HERE / "manifest_before.bin").write_bytes(manifest)
    LEDGER.write_bytes(after)
    MANIFEST.write_bytes(manifest.replace(old.encode(), new.encode()))
    (HERE / "registration.json").write_text(json.dumps(
        {"ledger_sha256": new, "evidence_sha256": audit_sha,
         "report_sha256": digest((HERE / "RESULTS.md").read_bytes())}, indent=2) + "\n", encoding="utf-8")
    print(new_id, new)


if __name__ == "__main__":
    main()
