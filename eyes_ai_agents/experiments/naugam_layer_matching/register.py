import csv
import hashlib
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    data = (HERE / "audit.json").read_bytes()
    audit = json.loads(data)
    assert audit["status"] == "PASS" and audit["snapshot_assignments"] == 3135
    assert audit["result_sha256"] == digest((HERE / "result.json").read_bytes())
    assert audit["checker_sha256"] == digest((HERE / "check.py").read_bytes())
    ledger, manifest = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N920,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == digest(original)
    row = [
        "N921", "Exact slot matching at every deck boundary", "OBSERVED",
        "Full1036 N913uniform/N913biased/actual;83D33RIGHTS8K41/full83first/sharedroot. "
        "Single-card exact forward/backward support plus per-boundary perfect-matching edge filtering, "
        "shared-root intersection. All three fixed point in two rounds. Zero matching removals at all 3135 "
        "snapshots. Only earlier nine initial exclusions on actual label66 slots66..74; 6880 root edges. "
        "Independent explicit-swap 260205 masks and alternate matching strong-connectivity audit; planted full "
        "positions retained,300 tiny matching oracles and n5/n7 literal transition checks. No joint trajectory "
        "or cipher exclusion. Full corpus only, raw0/header-inclusive/half-open. Audit SHA256=" + digest(data),
        "experiments/naugam_layer_matching/RESULTS.md",
        "Occupancy relaxation gives no extra pruning here. Simultaneous passive swaps and shared head choices remain unresolved."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    updated = original + stream.getvalue().encode()
    h = digest(updated)
    (HERE / "ledger_before.bin").write_bytes(original)
    (HERE / "manifest_before.bin").write_bytes(pins)
    for file, payload in [(ledger, updated), (manifest, pins[:match.start(1)] + h.encode() + pins[match.end(1):])]:
        temporary = HERE / (file.name + ".staged")
        temporary.write_bytes(payload)
        temporary.replace(file)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=h, audit_sha256=digest(data),
        report_sha256=digest((HERE / "RESULTS.md").read_bytes())), indent=2))


if __name__ == "__main__":
    main()
