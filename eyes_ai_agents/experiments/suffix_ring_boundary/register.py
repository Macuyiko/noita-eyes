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
    assert audit["status"]=="PASS"
    assert audit["result_sha256"]==sha((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"]==sha((HERE/"check.py").read_bytes())
    first,last = audit["cases"]
    assert first["witnesses"] and last["integer"]=="INFEASIBLE"
    outcomes = "/".join(r["integer"]+"+"+r["boolean"]+("+CHECKED" if r["verified"] else "") for r in audit["cases"])
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    old,pins = ledger.read_bytes(),manifest.read_bytes()
    assert old.splitlines()[-1].startswith(b"N931,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==sha(old)
    row = [
        "N932","First retained H3 boundary equality can repair the ring conflict","OBSERVED",
        "Full1036/unchanged83 circle skip-newer older-origin jump mod82/raw0 external/raw1:3 initialization. "
        "Compare removing E4[69]/W4[72] to removing E4[101]/W4[104] from H3-only33 ties. "
        "Recompute residues per scope0/26; H3 anchor gauge only when first tie retained. "
        "CP16/30s and independent Glucose proof attempt60s; "+outcomes+". "
        "Drop-first full physical witnesses, no plaintext meaning. Four pinned control certificates. "
        "Audit all kept indices, recomputed bounds, native/proof logs and replay full1009 each. "
        "No uniqueness or all-one-tie-repair claim; no other policy or cipher excluded. "
        "All exposed raw0/header-inclusive/half-open. AuditSHA256="+sha(evidence),
        "experiments/suffix_ring_boundary/RESULTS.md",
        "Boundary framing is consequential in the ring model. Any joint test of trimmed policies needs its own evidence."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    new = old+stream.getvalue().encode()
    h = sha(new)
    (HERE/"ledger_before.bin").write_bytes(old)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for dest,blob in [(ledger,new),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(dest.name+".staged")
        staged.write_bytes(blob)
        staged.replace(dest)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,
        audit_sha256=sha(evidence),report_sha256=sha((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
