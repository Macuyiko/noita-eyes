import hashlib
import json
import re

from run_anchor import HERE, LEFT, LOCAL, PREV, RIGHT, ROOT, finish, symbolic, verify_extension


if __name__ == "__main__":
    receipt = HERE / "result.json"
    outcome = symbolic.read(receipt)
    for path, digest in outcome["hashes"].items():
        assert symbolic.sha(ROOT / path) == digest
    state = symbolic.read(PREV / "result.json")["source"]
    ct = symbolic.read(symbolic.CORPUS)["full"]
    assert sum(map(len, ct.values())) == 1036
    actual = ct["E2"][3:118]
    truth = state["body"]
    truth_word = state["word"][LEFT:RIGHT]
    control = {"recipe": state["chart"], "word": truth_word}
    assert outcome["physical_control"]["status"] == "SAT"
    verify_extension(outcome["physical_control"], truth, truth_word)
    # When the first or final anchor emission is duplicated just outside,
    # the required card is on the wrong side of the read head/tail.
    sample = truth[LEFT:RIGHT]
    assert finish([sample[0], *sample], 1, len(sample) + 1, control)["status"] == "EXHAUSTED"
    assert finish([*sample, sample[-1]], 0, len(sample), control)["status"] == "EXHAUSTED"
    audit = {"status": "PASS", "result_sha256": symbolic.sha(receipt), "negative_controls": 2, "cases": {}}
    for tag in ("pinned", "blind", "eyes"):
        row = outcome[tag]
        for path, digest in row["files"].items():
            assert symbolic.sha(HERE / path) == digest
        whole = actual if tag == "eyes" else truth
        word = truth_word if tag == "pinned" else None
        n, cnf, _, _, _ = symbolic.encode(whole[LEFT:RIGHT], 4, LOCAL, 37, word, state["chart"] if word else None)
        digest = hashlib.sha256(f"p cnf {n} {len(cnf)}\n".encode("ascii"))
        for clause in cnf:
            digest.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        assert digest.hexdigest() == row["files"]["anchor_" + tag + ".cnf"]
        text = (HERE / ("anchor_" + tag + ".log")).read_text(encoding="utf-8")
        text = re.sub(r"\x1b\[[0-9;]*m", "", text)
        assert re.findall(r"^s (\w+)\s*$", text, re.M) == (
            [] if row["status"] == "UNKNOWN_OUTER" else [row["status"]])
        data = audit["cases"][tag] = {"status": row["status"], "seconds": row["seconds"]}
        if "witness" not in row:
            continue
        values = {int(v) for line in text.splitlines() if line.startswith("v ")
                  for v in line[2:].split()} - {0}
        assert len(values) == n and all(values.intersection(c) for c in cnf)
        symbolic.verify(row["witness"], whole[LEFT:RIGHT])
        data["replayed"] = {"cells": 71, "ties": 30}
        if "extension" not in row:
            continue
        grow = row["extension"]
        if grow["status"] == "SAT":
            verify_extension(grow, whole, row["witness"]["word"])
        elif grow["status"] == "EXHAUSTED":
            independently = finish(whole, LEFT, RIGHT, row["witness"])
            assert independently["status"] == "EXHAUSTED" and independently["nodes"] == grow["nodes"]
        data["extension"] = {key: grow[key] for key in ("status", "nodes", "best_cells")}
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))
