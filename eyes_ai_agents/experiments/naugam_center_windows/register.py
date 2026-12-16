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
    audit_file = HERE / "audit.json"
    audit = json.loads(audit_file.read_bytes())
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == digest((HERE / "result.json").read_bytes())
    assert audit["checker_sha256"] == digest((HERE / "check.py").read_bytes())
    assert audit["summaries"][-1]["center_only"] == [[0, 18, 50], [1, 20, 52]]
    ledger = ROOT / "ledger.csv"
    manifest = ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N918,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == digest(original)
    row = ["N919", "Joint local window feasibility by center-out origin search", "OBSERVED",
           "83D33RIGHTS8K41 model. Complete1036 per dataset; each panel most-repeated body windows widths16/24/32 plus full body. "
           "One interval deck, no shared reset. Forward/reverse/center deterministic orders each cap100k nodes. "
           "N913uniform10/16/15, N913biased21/19/20, actual19/11/16 witnesses; unions21/24/23 and every full body UNKNOWN. "
           "Actual E1[18:50) and W1[20:52) center-only at equal individual caps. 828 exhaustive tiny comparisons, "
           "147 physical witnesses and all 324 scheduled intervals audited. No exclusion. "
           "Raw0/header-inclusive/half-open. Audit SHA256=" + digest(audit_file.read_bytes()),
           "experiments/naugam_center_windows/RESULTS.md",
           "Search order supplies complementary witnesses but does not establish full body capability or cross-window deck consistency."]
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    payload = original + stream.getvalue().encode()
    new_hash = digest(payload)
    (HERE / "ledger_before.bin").write_bytes(original)
    (HERE / "manifest_before.bin").write_bytes(pins)
    for file, data in [(ledger, payload), (manifest, pins[:match.start(1)] + new_hash.encode() + pins[match.end(1):])]:
        staged = HERE / (file.name + ".staged")
        staged.write_bytes(data)
        staged.replace(file)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=new_hash,
        audit_sha256=digest(audit_file.read_bytes()), report_sha256=digest((HERE / "RESULTS.md").read_bytes())), indent=2))


if __name__ == "__main__":
    main()
