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
    proof = (HERE/"audit.json").read_bytes()
    audit = json.loads(proof)
    assert audit["status"]=="PASS"
    assert [r["best"] for r in audit["records"]]==[93,93,7]
    assert audit["result_sha256"]==digest((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"]==digest((HERE/"check.py").read_bytes())
    ledger,manifest = ROOT/"ledger.csv",ROOT/"SHA256SUMS.txt"
    before,pins = ledger.read_bytes(),manifest.read_bytes()
    assert before.splitlines()[-1].startswith(b"N933,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode()==digest(before)
    row = [
        "N934","Exhaustive glyph-defined lexicographic and Gray rings for N927","OBSERVED",
        "Same 93 inside-window ties30/31/32 and full1036 each. Shared direction order120 x axis priorities6 "
        "x coordinate mirrors8 x lex/reflected five-ary Gray2; restrict125 traversal to observed0..82, "
        "11520 specifications/2880 dihedral distinct rings. Both planted934000/1 full controls uniquely "
        "recover generating ring and all93 ties. Eyes maximum7 with2 rings; each policy max4. "
        "Exact conditional exclusion only this finite chart family plus joint93 ties. Independent recursive "
        "inventory and physical scoring, positive and best-ring replay, no plaintext claim. All data exposed "
        "raw0/header-inclusive/half-open. AuditSHA256="+digest(proof),
        "experiments/suffix_ring_glyph_orders/RESULTS.md",
        "Joint arbitrary-rank model remains unresolved. These glyph traversals do not supply its order."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    new = before+stream.getvalue().encode()
    h = digest(new)
    (HERE/"ledger_before.bin").write_bytes(before)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,data in [(ledger,new),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(path.name+".staged")
        staged.write_bytes(data)
        staged.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=digest(proof),
        report_sha256=digest((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__=="__main__":
    main()
