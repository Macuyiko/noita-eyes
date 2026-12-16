import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "three_slot_h1_minimum"
sys.path.insert(0, str(PREVIOUS))

import run as original


if __name__ == "__main__":
    # Reuse the immutable encoder and guarded worker, with this experiment's
    # CLI and artifact directory as the isolated invocation target.
    original.HERE = HERE
    original.__file__ = str(Path(__file__))
    if len(sys.argv) == 2:
        original.worker(sys.argv[1])
    else:
        control = original.read(PREVIOUS / "audit.json")
        assert control["status"] == "PASS" and set(control["proofs"]) == {"2", "3", "4"}
        refs = (original.CORPUS, original.WITNESS, original.SOURCE, PREVIOUS / "audit.json",
                PREVIOUS / "encode.py", PREVIOUS / "run.py", HERE / "PLAN.md", Path(__file__))
        receipt = {"hashes": {p.relative_to(original.ROOT).as_posix(): original.sha(p) for p in refs}, "cases": {}}
        for budget in range(5, 9):
            row = receipt["cases"][budget] = {"open": original.trial(f"{budget}_open")}
            if row["open"]["status"] == "SAT":
                row["fixed"] = original.trial(f"{budget}_fixed")
            (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
            if row.get("fixed", {}).get("status") == "SAT" or row["open"]["status"] not in {"SAT", "VERIFIED_UNSAT"}:
                break
