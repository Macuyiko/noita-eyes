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
    assert audit["status"]=="PASS" and audit["verified_inclusion_minimal_masks"]==[4]
    assert audit["result_sha256"]==sha((HERE/"corrected/result.json").read_bytes())
    assert audit["checker_sha256"]==sha((HERE/"check.py").read_bytes())
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    original,pins = ledger.read_bytes(),manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N930,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(original)
    row = [
        "N931","Verified H3-only conflict in the reversible ring-jump model","OBSERVED",
        "Full1036/raw0 external/raw1:3 warmup/shared83 circle skip newest and older-origin jump mod82. "
        "Independent proper subset CNFs all6 exact selected H1/2/3 entry policies, H3 gauge only when selected. "
        "Initial invalid Distinct export preserved; explicit pairwise rank inequalities and literal checks corrected it. "
        "Single Glucose4 proof worker each, six parallel subprocesses and45s wall guards. "
        "H3,H1H3,H2H3 DRAT-verified UNSAT. H3 alone is a policy-level minimal core; individual ties not localized. "
        "H1,H1H2 UNKNOWN; H2 search timeout but N927 ring independently replays. Two full pinned controls and H2 encoder SAT. "
        "No general cipher or alignment conclusion. All exposed, raw0 header-inclusive/half-open. AuditSHA256="+sha(evidence),
        "experiments/suffix_ring_policy_subsets/RESULTS.md",
        "The H3 boundary and internal ties are jointly incompatible here. Excluding individual ties or different mechanisms needs separate evidence."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    payload = original+stream.getvalue().encode()
    h = sha(payload)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for dest,blob in [(ledger,payload),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(dest.name+".staged")
        staged.write_bytes(blob)
        staged.replace(dest)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=sha(evidence),
        report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
