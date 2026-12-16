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
    assert audit["status"] == "PASS"
    for name, digest in [("result", "forward"), ("reverse", "reverse"), ("check", "checker")]:
        suffix = ".py" if name == "check" else ".json"
        assert audit[digest + "_sha256"] == sha((HERE / (name + suffix)).read_bytes())
    assert audit["verified"][-1] == dict(patterns=44, windows=111, reverse_witnesses=3)
    ledger, manifest = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
    original, pins = ledger.read_bytes(), manifest.read_bytes()
    assert original.splitlines()[-1].startswith(b"N917,")
    match = re.search(rb"(?m)^([a-f0-9]{64})(  ledger\.csv\r?$)", pins)
    assert match and match[1].decode() == sha(original)
    row = [
        "N918", "Local repeated ciphertext word feasibility with reverse witness recovery", "OBSERVED",
        "83D33RIGHTS8K41 arbitrary independent entry decks. Full sole1036 loaded. Every body window length5-10 "
        "with at least two repeated cells, deduplicated by pattern. N913uniform83/N913biased73/actual44 patterns, "
        "115/94/111 windows. Forward 200000-node cap leaves13/1/3 UNKNOWN. Separately declared matched reverse "
        "pass gives all17 witnesses at <=41 nodes. All200 patterns physically replay independently, all320 intervals "
        "re-enumerated. Exhaustive tiny legal input pattern equivalence each direction. Local support only, no "
        "shared reset compatibility or decipherment. Raw0/header-inclusive/half-open. Audit SHA256=" + sha(audit_path.read_bytes()),
        "experiments/naugam_local_words/RESULTS.md",
        "Local evidence retains the tested point. Reverse search may help with harder constraints while shared-state consistency remains open."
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
        report_sha256=sha((HERE / "RESULTS.md").read_bytes()), audit_sha256=sha(audit_path.read_bytes())), indent=2))


if __name__ == "__main__":
    main()
