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
    audit_data = (HERE / "audit.json").read_bytes()
    audit = json.loads(audit_data)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == digest((HERE / "result.json").read_bytes())
    assert audit["checker_sha256"] == digest((HERE / "check.py").read_bytes())
    assert [x["binary_exclusions"] for x in audit["summaries"]] == [10323, 8880, 16736]
    ledger = ROOT / "ledger.csv"
    manifest = ROOT / "SHA256SUMS.txt"
    before, old_pins = ledger.read_bytes(), manifest.read_bytes()
    assert before.splitlines()[-1].startswith(b"N921,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", old_pins)
    assert match and match[1].decode() == digest(before)
    row = [
        "N922", "Combined two-step head support through all one-card domains", "OBSERVED",
        "Same83D33RIGHTS8K41/full83first/common-root N921 domains. N913uniform/biased/actual complete1036 each. "
        "Every adjacent ordered head pair shared across all independent card traces, then exact chain join. "
        "1741885 tuples per dataset, surviving1726765/1728208/1716990, extra binary excludes10323/8880/16736 "
        "beyond unary and immediate ciphertext equality. Chain removes zero tuples or unary values; actual42759 heads. "
        "Planted positions and pairs retained, tiny literal and chain oracles, independent full physical-slot audit. "
        "No solver speedup, trajectory witness or exclusion. Raw0/header-inclusive/half-open. Audit SHA256=" + digest(audit_data),
        "experiments/naugam_adjacent_heads/RESULTS.md",
        "Binary restrictions quantify added structure while leaving the chain open. No claim of full physical recovery."
    ]
    serialized = io.StringIO(newline="")
    csv.writer(serialized, lineterminator="\r\n").writerow(row)
    after = before + serialized.getvalue().encode()
    h = digest(after)
    (HERE / "ledger_before.bin").write_bytes(before)
    (HERE / "manifest_before.bin").write_bytes(old_pins)
    for file, payload in [(ledger, after), (manifest, old_pins[:match.start(1)] + h.encode() + old_pins[match.end(1):])]:
        temporary = HERE / (file.name + ".staged")
        temporary.write_bytes(payload)
        temporary.replace(file)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=h,
        audit_sha256=digest(audit_data), report_sha256=digest((HERE / "RESULTS.md").read_bytes())), indent=2))


if __name__ == "__main__":
    main()
