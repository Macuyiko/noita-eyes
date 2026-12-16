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
    assert audit["status"]=="PASS" and audit["target_implied_pairs"]==48
    for name, ext, field in [("result",".json","result"),("chain",".json","chain"),("check",".py","checker")]:
        assert audit[field+"_sha256"]==sha((HERE/(name+ext)).read_bytes())
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N928,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(original)
    row = [
        "N929", "Short signed sums and full aligned difference chains for the N927 ring", "OBSERVED",
        "Full1036 each N927 two controls and Eyes; all7 subsets H1/H2/H3 entry ties. Exact signed sums through3 terms "
        "yield9 target pair bounds, all H3. Separately frozen full directed-pair-difference propagation to zero/negative "
        "gives27 direct target bounds at radius1..6 and48 with shortest-path closure. Both control keys and H2 witness retained "
        "under their policies. No overcrowded neighborhood or empty residue in any case. Independent sparse certificates, "
        "short census and graph path audit. No fit/plaintext/exclusion. Raw0/header-inclusive/half-open. Audit SHA256="+sha(evidence),
        "experiments/suffix_ring_short_sums/RESULTS.md",
        "Exploit verified geometric restrictions if a calibrated full model test becomes useful. The joint model remains unresolved."
    ]
    text = io.StringIO(newline="")
    csv.writer(text,lineterminator="\r\n").writerow(row)
    after = original+text.getvalue().encode()
    h = sha(after)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,blob in [(ledger,after),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(path.name+".staged")
        staged.write_bytes(blob)
        staged.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,
        audit_sha256=sha(evidence),report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
