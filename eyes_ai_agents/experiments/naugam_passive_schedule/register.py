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
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == digest((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"] == digest((HERE/"check.py").read_bytes())
    assert [x["demand"] for x in audit["summaries"]] == [4,3,7]
    assert not any(x["forced_steps"] for x in audit["summaries"])
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    prior, pins = ledger.read_bytes(), manifest.read_bytes()
    assert prior.splitlines()[-1].startswith(b"N925,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)",pins)
    assert match and match[1].decode() == digest(prior)
    row = [
        "N926", "Repeat-gap passive swap demands matched to exact eligible times", "OBSERVED",
        "83D33RIGHTS8K41/full83first/N921 domains; all full1036 N913uniform,biased and actual. "
        "Repeat gaps476/483/474; independently supported min-count and any-path eligible steps. "
        "Bipartite unit-time scheduling all panels feasible, total demands4/3/7, zero forced times. "
        "New timing test relative to N845 scalar total, weaker overall budgets and not a joint trajectory. "
        "400 tiny exhaustive head oracles, all1433 gaps/planted paths/time assignments and avoidability checked. "
        "No cipher exclusion or key fit. Raw0/header-inclusive. AuditSHA256="+digest(proof),
        "experiments/naugam_passive_schedule/RESULTS.md",
        "Independent gap obligations put little pressure on the available swaps at these parameters."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream,lineterminator="\r\n").writerow(row)
    new = prior + stream.getvalue().encode()
    h = digest(new)
    (HERE/"ledger_before.bin").write_bytes(prior)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,data in [(ledger,new),(manifest,pins[:match.start(1)] + h.encode() + pins[match.end(1):])]:
        tmp = HERE/(path.name+".staged")
        tmp.write_bytes(data)
        tmp.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=digest(proof),
        report_sha256=digest((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__ == "__main__":
    main()
