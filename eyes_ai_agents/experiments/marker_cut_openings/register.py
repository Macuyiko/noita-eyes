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
    evidence = (HERE/"audit.json").read_bytes()
    audit = json.loads(evidence)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == sha((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"] == sha((HERE/"check.py").read_bytes())
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    old, pins = ledger.read_bytes(), manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b"N924,")
    m = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)", pins)
    assert m and m[1].decode() == sha(old)
    row = [
        "N925", "Cyclic 0/27 marker cuts versus literal common openings", "OBSERVED",
        "Sole full1036, explicit body1027 view; 0/27/either x both directions x skip0/1 x both frames, "
        "all24 proposed configurations share zero initial symbols across applicable panels. Every exact matched "
        "group has at least2 arbitrary-cut common symbols. Same-count 7/12/53 contextual cuts. Full nine-panel "
        "unrestricted cyclic scan yields only forward66,5 at raw1 in every panel and exactly its reverse, both frames. "
        "Independent direct-prefix audit all48 cases and4 all-panel scans,64 exhaustive tiny cut-tuple comparisons. "
        "Excludes only tested literal marker-common-opening conjunction. All data exposed/raw0-header-inclusive. "
        "Audit SHA256="+sha(evidence),
        "experiments/marker_cut_openings/RESULTS.md",
        "Stored common opening uniquely anchored among all-panel literal bigrams under cyclic cuts. Other marker semantics still open."
    ]
    fd = io.StringIO(newline="")
    csv.writer(fd,lineterminator="\r\n").writerow(row)
    updated = old + fd.getvalue().encode()
    h = sha(updated)
    (HERE/"ledger_before.bin").write_bytes(old)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,blob in [(ledger,updated),(manifest,pins[:m.start(1)]+h.encode()+pins[m.end(1):])]:
        staged = HERE/(path.name+".staged")
        staged.write_bytes(blob)
        staged.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,
        audit_sha256=sha(evidence), report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__ == "__main__":
    main()
