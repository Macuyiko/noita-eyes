import csv
import hashlib
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    audit_bytes = (HERE / "audit.json").read_bytes()
    audit = json.loads(audit_bytes)
    assert audit["status"] == "PASS"
    assert [item["total"] for item in audit["summaries"]] == [1400, 174, 2639]
    assert audit["result_sha256"] == sha((HERE / "result.json").read_bytes())
    assert audit["checker_sha256"] == sha((HERE / "check.py").read_bytes())
    ledger = ROOT / "ledger.csv"
    manifest = ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N922,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(original)
    row = [
        "N923", "Full single-card history supports over shared adjacent head relations", "OBSERVED",
        "N921 initial position domains plus N922 pairs at 83D33RIGHTS8K41/full first/common root. "
        "Exact position×head forward/backward per card, intersect pair supports and root domains each round. "
        "Full1036 N913uniform/biased/actual fixed points after4/2/4 rounds, extra pair removals1400/174/2639, "
        "actual28 further unary head removals, no fixed heads or new root restrictions. Native300 tiny exhaustive oracles, "
        "independent sample30 target removals and all6162 planted pairs across control rounds. "
        "All exposure recorded, raw0/header-inclusive/half-open. No compatibility witness or cipher exclusion. Audit SHA256=" + sha(audit_bytes),
        "experiments/naugam_card_pair_paths/RESULTS.md",
        "Further unary and binary pruning does not resolve shared full-word consistency. No recovery performance claim."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    updated = original + stream.getvalue().encode()
    h = sha(updated)
    (HERE / "ledger_before.bin").write_bytes(original)
    (HERE / "manifest_before.bin").write_bytes(pins)
    for dest, body in [(ledger, updated), (manifest, pins[:match.start(1)] + h.encode() + pins[match.end(1):])]:
        staged = HERE / (dest.name + ".staged")
        staged.write_bytes(body)
        staged.replace(dest)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=h,
         audit_sha256=sha(audit_bytes), report_sha256=sha((HERE / "RESULTS.md").read_bytes())), indent=2))


if __name__ == "__main__":
    main()
