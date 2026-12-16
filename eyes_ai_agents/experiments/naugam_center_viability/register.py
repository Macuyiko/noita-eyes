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
    audit_data = (HERE / "audit.json").read_bytes()
    audit = json.loads(audit_data)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == sha((HERE / "result.json").read_bytes())
    assert audit["checker_sha256"] == sha((HERE / "check.py").read_bytes())
    assert [a["witnesses"] for a in audit["summaries"]] == [18, 22, 17]
    assert all(not a["added_beyond_union"] and not a["whole_bodies"] for a in audit["summaries"])
    ledger, manifest = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N919,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(original)
    row = [
        "N920", "Both-side one-card viability on N919 center-out search", "OBSERVED",
        "Same83D33RIGHTS8K41, all N919 intervals/cuts/orders/100000 nodes. "
        "Check all bound labels on advancing side and fresh label on both. Witnesses18/22/17 versus15/20/16, "
        "zero beyond N919 three-arm union; all whole bodies UNKNOWN. Target91,145 fewer nodes but21.537s versus1.14s Python. "
        "1827 tiny pattern-cut checks,229179 separate physical-frame preimage checks,152589 planted retention checks "
        "and57 literal witness replays pass. Full1036 per dataset; actual preexposed, raw0/header-inclusive/half-open. "
        "No shared-root fit or exclusion. Audit SHA256=" + sha(audit_data),
        "experiments/naugam_center_viability/RESULTS.md",
        "This one-card per-node implementation misses the practical gain gate. Its results leave joint feasibility open."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    updated = original + stream.getvalue().encode()
    (HERE / "ledger_before.bin").write_bytes(original)
    (HERE / "manifest_before.bin").write_bytes(pins)
    new_hash = sha(updated)
    for path, data in [(ledger, updated), (manifest, pins[:match.start(1)] + new_hash.encode() + pins[match.end(1):])]:
        stage = HERE / (path.name + ".staged")
        stage.write_bytes(data)
        stage.replace(path)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=new_hash, audit_sha256=sha(audit_data),
        report_sha256=sha((HERE / "RESULTS.md").read_bytes())), indent=2))


if __name__ == "__main__":
    main()
