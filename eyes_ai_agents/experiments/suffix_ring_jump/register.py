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
    audit_bytes = (HERE/"audit.json").read_bytes()
    audit = json.loads(audit_bytes)
    assert audit["status"] == "PASS"
    assert audit["result_sha256"] == digest((HERE/"result.json").read_bytes())
    assert audit["checker_sha256"] == digest((HERE/"check.py").read_bytes())
    cases = audit["native_cases"]
    statuses = "/".join(c["status"] for c in cases)
    ledger, manifest = ROOT/"ledger.csv", ROOT/"SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N926,")
    match = re.search(rb"(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == digest(original)
    row = [
        "N927", "Single omitted-label circular jump order for a reversible two-output register", "UNRESOLVED",
        "New restricted N516 family: common83 circle, state older a/newer b, omit b and jump u from a modulo82; "
        "bijective per input, universally no adjacent doubles. Full1036 raw0 external/raw1:3 warmup, 1009 outputs; "
        "H1/H2/H3 N365 entry hypotheses only. Both synthesized full positives and individual H1/H2/H3 and joint: "
        + statuses + ". OR-Tools9.15.6755/16 workers/30s, presolve and search logs. "
        "Uncapped82 offsets, arbitrary ring, no language or supplied-key hint; both true sources checked, "
        "literal replay of all witnesses and inputs. UNKNOWN stays open. No historical recovery. Audit SHA256="
        + digest(audit_bytes),
        "experiments/suffix_ring_jump/RESULTS.md",
        "Checked outputs give conditional compatibility only. An unknown-ring recovery method needs better planted calibration."
    ]
    text = io.StringIO(newline="")
    csv.writer(text,lineterminator="\r\n").writerow(row)
    after = original + text.getvalue().encode()
    h = digest(after)
    (HERE/"ledger_before.bin").write_bytes(original)
    (HERE/"manifest_before.bin").write_bytes(pins)
    for path,payload in [(ledger,after),(manifest,pins[:match.start(1)]+h.encode()+pins[match.end(1):])]:
        staged = HERE/(path.name+".staged")
        staged.write_bytes(payload)
        staged.replace(path)
    (HERE/"registration.json").write_text(json.dumps(dict(ledger_sha256=h,audit_sha256=digest(audit_bytes),
        report_sha256=digest((HERE/"RESULTS.md").read_bytes())),indent=2))


if __name__ == "__main__":
    main()
