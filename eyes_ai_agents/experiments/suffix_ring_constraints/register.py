import csv
import hashlib
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    evidence = (HERE/"audit.json").read_bytes()
    audit = json.loads(evidence)
    assert audit["status"]=="PASS" and audit["cases"]==21
    assert audit["result_sha256"]==sha((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"]==sha((HERE/"check.py").read_bytes())
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N927,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(original)
    row = [
        "N928", "Exact adjacency and cycle consequences for the N927 ring", "OBSERVED",
        "Full1036 N927 two controls and actual, all seven subsets of H1/H2/H3 entry ties, identical triples and "
        "singleton-jump merging. All21 relaxations open. Only actual H3-containing policies force adjacency "
        "5--57 from E4[67:70)=(26,79,57) and W4[70:73)=(26,63,5). Exact five-label cyclic order "
        "26,79,5,57,63 up to reversal with adjacency,1/246 of all oriented rings for this tie alone. "
        "No additional nonzero cycle restrictions or solver. Both source rings and H2 witness kept. "
        "18336 tiny positive geometry checks and independent closure/edge/order audit. All exposed raw0 "
        "header-inclusive half-open, no key recovery or cipher exclusions. Audit SHA256="+sha(evidence),
        "experiments/suffix_ring_constraints/RESULTS.md",
        "One conditional structural ring restriction, with joint ring and plaintext still open."
    ]
    text = io.StringIO(newline="")
    csv.writer(text,lineterminator="\r\n").writerow(row)
    updated = original + text.getvalue().encode()
    h = sha(updated)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for file,blob in [(ledger,updated),(manifest,pins[:match.start(1)] + h.encode() + pins[match.end(1):])]:
        staged = HERE/(file.name+".staged")
        staged.write_bytes(blob)
        staged.replace(file)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=sha(evidence),
        report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
