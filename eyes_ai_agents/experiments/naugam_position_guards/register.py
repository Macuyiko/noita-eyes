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
    audit_path = HERE / "audit.json"
    audit = json.loads(audit_path.read_bytes())
    assert audit["result_sha256"] == sha((HERE / "result.json").read_bytes())
    assert audit["counts"] == dict(new_conflicts=0, baseline_conflicts=20, new_root_literals=0, new_head_literals=8)
    assert audit["practical_signal"] is False
    ledger = ROOT / "ledger.csv"
    manifest = ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N916,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(original)
    row = [
        "N917", "Position guards on five existing N902 reference steps", "OBSERVED",
        "On full exposed 899000 control, append 32086 clauses and 2989 vars to unchanged N902 base. "
        "Same-source slot copies transport possible mismatch flags. Guard shared ciphertext head equivalences. "
        "88 paired Glucose4 propagation probes per arm, seed917000, 0/8/16/32/48/64 true root reveals and paired swaps. "
        "Eight extra negative head literals on two probes, zero extra root bits, same 20 conflicts. Practical signal threshold missed. "
        "Independent 72000 tiny transitions, 36 known source steps, both formula portions and full known assignment checked. "
        "No full SAT search or actual fit. Sole1036 corpus loaded and hashed. Raw0 inclusive-header half-open coords. Audit SHA256=" + sha(audit_path.read_bytes()),
        "experiments/naugam_position_guards/RESULTS.md",
        "Five-edge guard propagation result only. Longer virtual paths or exact differences require separate evidence."
    ]
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerow(row)
    updated = original + stream.getvalue().encode()
    replacement = pins[:match.start(1)] + sha(updated).encode() + pins[match.end(1):]
    (HERE / "ledger_before.bin").write_bytes(original)
    (HERE / "manifest_before.bin").write_bytes(pins)
    for path, content in [(ledger, updated), (manifest, replacement)]:
        stage = HERE / (path.name + ".staged")
        stage.write_bytes(content)
        stage.replace(path)
    (HERE / "registration.json").write_text(json.dumps(dict(ledger_sha256=sha(updated),
          report_sha256=sha((HERE / "RESULTS.md").read_bytes()), audit_sha256=sha(audit_path.read_bytes()),
          checker_sha256=sha((HERE / "check.py").read_bytes())), indent=2) + "\n")


if __name__ == "__main__":
    main()
