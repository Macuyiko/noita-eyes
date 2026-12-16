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


def register(previous, row, report_dir, evidence_name):
    ledger, manifest = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith((previous + ",").encode())
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(original)
    evidence = (report_dir / evidence_name).read_bytes()
    report = (report_dir / "RESULTS.md").read_bytes()
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    new = original + stream.getvalue().encode()
    digest = sha(new)
    (report_dir / "ledger_before.bin").write_bytes(original)
    (report_dir / "manifest_before.bin").write_bytes(pins)
    for dest, payload in [(ledger, new), (manifest, pins[:match.start(1)] + digest.encode() + pins[match.end(1):])]:
        staging = report_dir / (dest.name + ".staged")
        staging.write_bytes(payload)
        staging.replace(dest)
    (report_dir / "registration.json").write_text(json.dumps(dict(
        ledger_sha256=digest, evidence_sha256=sha(evidence), report_sha256=sha(report)), indent=2))


if __name__ == "__main__":
    evidence = (HERE / "audit.json").read_bytes()
    audit = json.loads(evidence)
    assert audit["status"] == "PASS"
    assert [c["energy"] for c in audit["cases"]] == [957, 664, 350]
    assert audit["result_sha256"] == sha((HERE / "result.json").read_bytes())
    register("N935", [
        "N936", "Incremental parallel tempering for N933 joint inside-window ring ties", "UNRESOLVED",
        "Full1036 each exposed N927 plants and Eyes. Sixteen replicas, fixed 33,554,432 proposals each. "
        "Squared centered jump difference minima 957/664/350, exact ties14/16/25 of93. "
        "No known recovery, witness or exclusion. All24576 endpoint scores, exchanges and selection checked. "
        "AuditSHA256=" + sha(evidence),
        "experiments/suffix_ring_tempering/RESULTS.md",
        "The objective does not establish compatibility. Exact recovery on planted examples remains a prerequisite."
    ], HERE, "audit.json")
