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
    for field, name in [("result", "result.json"), ("checker", "check.py")]:
        assert audit[field + "_sha256"] == sha((HERE / name).read_bytes())
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    old, pins = ledger.read_bytes(), manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b"N923,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(old)
    row = [
        "N924", "Exact frequency-conditioned reference for labels 0 and 27", "OBSERVED",
        "Sole full1036, explicit body1027 view. Six zeroes, three27s including E4 raw0, both labels only "
        "at-most-once per panel. None terminal. Exact conditional tail placement preserves joint rare counts, "
        "lengths, all shared openings, included headers, disjoint slots and rare self-neighbor absence. "
        "Inclusive individual11.402/68.957pct, joint7.862pct, body joint10.135pct. Same-count peers7/12/53 "
        "same individual reference as0. Marginal null not full histogram/long-range recurrence, labels chosen posthoc. "
        "192 tiny exhaustive checks and independent joint inclusion-exclusion. "
        "No cyclic-cut conclusion or key fit. Raw0/header-inclusive. Audit SHA256=" + sha(audit_data),
        "experiments/rare_panel_markers/RESULTS.md",
        "Literal stored end hypothesis fails. A cyclic interpretation needs a separate testable prediction."
    ]
    text = io.StringIO(newline="")
    csv.writer(text, lineterminator="\r\n").writerow(row)
    new = old + text.getvalue().encode()
    h = sha(new)
    (HERE/"ledger_before.bin").write_bytes(old)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path, blob in [(ledger,new),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        temp = HERE/(path.name+".staged")
        temp.write_bytes(blob)
        temp.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,
        audit_sha256=sha(audit_data), report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__ == "__main__":
    main()
