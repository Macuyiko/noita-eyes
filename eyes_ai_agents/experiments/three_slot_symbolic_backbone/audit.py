import hashlib
import itertools
import json
import re

from pysat.solvers import Solver

from run import CORPUS, HERE, ROOT, SOURCE, WINDOW, encode, normal, read, sha, verify


def check_small():
    patterns = {normal(row) for row in itertools.product(range(4), repeat=4)}
    charts = list(itertools.product(range(1), range(3), range(5), range(7)))
    words = [row for row in itertools.product(range(5), repeat=4) if row[1] == row[3]]
    expected = set()
    for attaches in charts:
        for attachment in range(9):
            perm = []
            for input_code, slot in enumerate((*attaches, attachment)):
                h, t = 2 * input_code + 1, 2 * input_code + 2
                row = list(range(11))
                row[h], row[t], row[slot] = slot, h, t
                perm.append(row)
            for word in words:
                state, labels = list(range(11)), []
                for u in word:
                    labels.append(state[2 * u + 1])
                    state = [state[i] for i in perm[u]]
                expected.add(normal(labels))
    for pattern in sorted(patterns):
        _, clauses, _, _, _ = encode(pattern, 4, (1, 3, 1), 1)
        with Solver(name="g4", bootstrap_with=clauses) as s:
            assert s.solve() == (pattern in expected)
    return {"labelled_charts": len(charts), "patterns": len(patterns), "positives": len(expected)}


if __name__ == "__main__":
    path = HERE / "result.json"
    receipt = read(path)
    for p, digest in receipt["hashes"].items():
        assert sha(ROOT / p) == digest
    source = receipt["source"]
    plant = read(SOURCE)["cases"][0]["source"]
    assert source["word"] == plant["words"]["E2"] and source["deck"] == plant["decks"]["E2"]
    verify({"word": source["word"], "deck": source["deck"], "recipe": source["chart"]}, source["body"])
    actual = read(CORPUS)["full"]
    assert sum(map(len, actual.values())) == 1036
    audit = {"status": "PASS", "result_sha256": sha(path), "tiny_4": check_small(), "cases": {}}
    for tag in ("pinned", "blind", "eyes"):
        row = receipt[tag]
        for name, digest in row["files"].items():
            assert sha(HERE / name) == digest
        body = actual["E2"][3:118] if tag == "eyes" else source["body"]
        known = source["word"] if tag == "pinned" else None
        chart = source["chart"] if known else None
        top, clauses, _, _, _ = encode(body, 4, WINDOW, 37, known, chart)
        formula = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
        for clause in clauses:
            formula.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        assert formula.hexdigest() == row["files"][tag + ".cnf"]
        log = (HERE / (tag + ".log")).read_text(encoding="utf-8")
        log = re.sub(r"\x1b\[[0-9;]*m", "", log)
        verdicts = re.findall(r"^s (\w+)\s*$", log, re.M)
        assert verdicts == ([] if row["status"] == "UNKNOWN_OUTER" else [row["status"]])
        workers = re.findall(r"^c\| K(\d+)\s+\| (\d+)\s+\| \d+\s+\| \d+\s+\| (\d+)\s+\|", log, re.M)
        if verdicts:
            assert {int(w) for w, _, _ in workers} == set(range(12))
        checked = audit["cases"][tag] = {
            "status": row["status"],
            "active_workers": sum(int(c) > 0 and int(d) > 0 for _, c, d in workers),
            "seconds": row["seconds"], "variables": top, "clauses": len(clauses)}
        if "witness" in row:
            values = {int(x) for ll in log.splitlines() if ll.startswith("v ")
                      for x in ll[2:].split()} - {0}
            assert len(values) == top and all(values.intersection(c) for c in clauses)
            verify(row["witness"], body)
            checked["replay"] = {"cells": 115, "ties": 30, "parents": row["witness"]["recipe"][:4]}
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))
