import hashlib
import importlib.util
import json
import re

from batch import HERE, PREV, PREVIOUS, ROOT, bit_formula, onehot


def check_cnf(body, chart, word, formula):
    nv, clauses, _, _ = bit_formula(body, chart, onehot.WINDOW, 38, word)
    digest = hashlib.sha256(f"p cnf {nv} {len(clauses)}\n".encode("ascii"))
    for clause in clauses:
        digest.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    assert digest.hexdigest() == onehot.sha(formula)
    return nv, clauses


def main():
    spec = importlib.util.spec_from_file_location("independent_three_parent_replay", PREVIOUS / "check.py")
    auditor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(auditor)
    archived = onehot.read(PREVIOUS / "result.json")["cases"]
    rows = onehot.read(onehot.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    actual = rows["E2"][3:118]
    receipt = HERE / "result.json"
    data = onehot.read(receipt)
    for r, digest in data["hashes"].items():
        assert onehot.sha(ROOT / r) == digest
    assert list(data["cases"]) == [k for k, _ in onehot.BACKBONES if k not in {"edge_H", "star"}]
    results = {"status": "PASS", "result_sha256": onehot.sha(receipt), "cases": {}}
    for shape, case in data["cases"].items():
        chart = case["chart"]
        assert chart == dict(onehot.BACKBONES)[shape]
        assert case == onehot.read(HERE / (shape + ".json"))
        truth = archived[shape]["source"]
        auditor.verify(truth, truth["body"], chart)
        assert "witness" in case["pinned"]
        assert ("eyes" in case) == ("witness" in case["blind"])
        out = results["cases"][shape] = {}
        for tag in ("pinned", "blind", "eyes"):
            if tag not in case:
                out[tag] = {"status": "UNRUN"}
                continue
            row = case[tag]
            for file, digest in row["files"].items():
                assert onehot.sha(HERE / file) == digest
            file = HERE / (shape + "_" + tag)
            ct = actual if tag == "eyes" else truth["body"]
            cv = truth["recipe"] if tag == "pinned" else chart
            word = truth["word"] if tag == "pinned" else None
            nv, clauses = check_cnf(ct, cv, word, file.with_suffix(".cnf"))
            assert (nv, len(clauses)) == (row["variables"], row["clauses"])
            log = file.with_suffix(".log").read_text(encoding="utf-8")
            log = re.sub(r"\x1b\[[0-9;]*m", "", log)
            verdicts = re.findall(r"^s (\w+)\s*$", log, re.M)
            assert verdicts == ([] if row["status"] == "UNKNOWN_OUTER" else [row["status"]])
            workers = re.findall(r"^c\| K(\d+)\s+\| (\d+)\s+\| \d+\s+\| \d+\s+\| (\d+)\s+\|", log, re.M)
            if verdicts:
                assert {int(w) for w, _, _ in workers} == set(range(7))
            out[tag] = {"status": row["status"], "seconds": row["seconds"],
                        "active_workers": sum(int(c) > 0 and int(d) > 0 for _, c, d in workers)}
            if "witness" in row:
                auditor.verify(row["witness"], ct, chart)
                vals = {int(v) for line in log.splitlines() if line.startswith("v ")
                        for v in line[2:].split()} - {0}
                assert len(vals) == nv and all(vals.intersection(c) for c in clauses)
                out[tag]["replay"] = {"cells": 115, "ties": 30}
        print(shape, out["blind"]["status"], out["eyes"]["status"], flush=True)
    proof_file = HERE / "edge_check.json"
    proof = onehot.read(proof_file)
    for relative, digest in proof["hashes"].items():
        assert onehot.sha(ROOT / relative) == digest
    raw = (HERE / "edge_check.log").read_bytes()
    assert (proof["status"] == "VERIFIED_UNSAT") == (b"s VERIFIED" in raw)
    results["retained_edge_proof"] = {"status": proof["status"], "seconds": proof["seconds"],
                                      "sha256": onehot.sha(proof_file)}
    (HERE / "audit.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
