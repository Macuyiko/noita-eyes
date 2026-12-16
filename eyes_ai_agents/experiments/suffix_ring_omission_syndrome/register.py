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
    assert audit["status"]=="PASS" and audit["consistent_counts"][-1]==[1,8,78,496]
    for name,key in [("result.json","result"),("packing.json","packing"),("check.py","checker")]:
        assert sha((HERE/name).read_bytes())==audit[key+"_sha256"]
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    original,pins = ledger.read_bytes(),manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N934,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(original)
    row = [
        "N935","At least four unequal omission corrections under joint inside-window ring ties","OBSERVED",
        "Full1036 target and both N927 plants; N933 trimtwo93 ties. GF83 exact rank equations with RHS in{-1,0,1}. "
        "Zero RHS target forces groups68/2 and2279 equal-position pairs; no single-policy zero collisions. "
        "Exact syndrome join weights0..3 plus collision certificates excludes all small corrections, "
        "1/8/78/496 linearly consistent candidates, all rank-invalid. Independent direct enumeration "
        "and9767 modular certificate checks across scopes. Controls require >=4 too, true41/39. "
        "Disjoint packing weaker2 actual, separate exposed diagnostic. No ring fit or full model exclusion. "
        "All exposed raw0/header-inclusive. AuditSHA256="+sha(evidence),
        "experiments/suffix_ring_omission_syndrome/RESULTS.md",
        "Small correction count is ruled out, while the full ring with unrestricted omissions remains open."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    new = original+stream.getvalue().encode()
    h = sha(new)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for dest,payload in [(ledger,new),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        tmp = HERE/(dest.name+".staged")
        tmp.write_bytes(payload)
        tmp.replace(dest)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=sha(evidence),
        report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
