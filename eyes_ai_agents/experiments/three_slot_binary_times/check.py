import hashlib
import importlib.util
import json
import re

from pilot import HERE, PREVIOUS, ROOT, bit_formula, onehot


def main():
    src = HERE / "result.json"
    data = onehot.read(src)
    for f, digest in data["hashes"].items():
        assert onehot.sha(ROOT / f) == digest
    assert data["tiny"] == 520 and ("eyes" in data) == ("witness" in data["blind"])
    spec = importlib.util.spec_from_file_location("verify_three_parents", PREVIOUS / "check.py")
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    previous = onehot.read(PREVIOUS / "result.json")
    source = previous["cases"]["edge_H"]["source"]
    chart = source["recipe"]
    ct = onehot.read(onehot.CORPUS)["full"]["E2"][3:118]
    report = {"status": "PASS", "result_sha256": onehot.sha(src), "cases": {}}
    for tag in ("pinned", "blind", "eyes"):
        if tag not in data:
            report["cases"][tag] = {"status": "UNRUN"}
            continue
        row = data[tag]
        for f, digest in row["files"].items():
            assert onehot.sha(HERE / f) == digest
        body = ct if tag == "eyes" else source["body"]
        known = source["word"] if tag == "pinned" else None
        nv, lines, _, _ = bit_formula(body, chart if known else chart[:3], onehot.WINDOW, 38, known)
        digest = hashlib.sha256(f"p cnf {nv} {len(lines)}\n".encode("ascii"))
        for clause in lines:
            digest.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        assert digest.hexdigest() == row["files"][tag + ".cnf"]
        raw = (HERE / (tag + ".log")).read_text(encoding="utf-8")
        raw = re.sub(r"\x1b\[[0-9;]*m", "", raw)
        labels = re.findall(r"^s (\w+)\s*$", raw, re.M)
        assert labels == ([] if row["status"] == "UNKNOWN_OUTER" else [row["status"]])
        found = re.findall(r"^c\| K(\d+)\s+\| (\d+)\s+\| \d+\s+\| \d+\s+\| (\d+)\s+\|", raw, re.M)
        if labels:
            assert {int(w) for w, _, _ in found} == set(range(16))
        rec = report["cases"][tag] = {"status": row["status"], "seconds": row["seconds"],
                                      "active_workers": sum(int(c) > 0 and int(d) > 0 for _, c, d in found),
                                      "variables": nv, "clauses": len(lines)}
        if "witness" in row:
            checks.verify(row["witness"], body, chart[:3])
            vals = {int(v) for text in raw.splitlines() if text.startswith("v ")
                    for v in text[2:].split()} - {0}
            assert len(vals) == nv and all(vals.intersection(c) for c in lines)
            rec["replay"] = {"cells": 115, "ties": 30}
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
