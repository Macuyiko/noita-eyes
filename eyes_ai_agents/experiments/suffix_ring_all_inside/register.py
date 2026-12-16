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
    assert audit["status"]=="PASS" and audit["total_ties"]==93
    assert audit["result_sha256"]==sha((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"]==sha((HERE/"check.py").read_bytes())
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    old,pins = ledger.read_bytes(),manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b"N932,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(old)
    row = [
        "N933","Joint inside-window alignments tested on the reversible jump ring","UNRESOLVED",
        "Same full1036 each, shared83 ring skip newer jump from older all82, raw0 external/raw1:3 warmup. "
        "From each H1/H2/H3 trim remove its first retained input equality, leaving30/31/32=93. "
        "Every state fully inside aligned windows. Deleted-rank70-active-label distinct ranks extend "
        "to full83; centered representation recomputes zero residue restrictions. No discarded H3 gauge. "
        "Both CP16/30s active search and UNKNOWN, four fixed-key controls pass independent physical replay. "
        "Audit field name fixed without native retry; full logs/hashes. No exclusion or witness. "
        "Raw0/header-inclusive/half-open. AuditSHA256="+sha(evidence),
        "experiments/suffix_ring_all_inside/RESULTS.md",
        "Joint trim-two remains open, separate from the certified original boundary-tie exclusion."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    updated = old+stream.getvalue().encode()
    h = sha(updated)
    (HERE/"ledger_before.bin").write_bytes(old)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for dest,blob in [(ledger,updated),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(dest.name+".staged")
        staged.write_bytes(blob)
        staged.replace(dest)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=sha(evidence),
        report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
