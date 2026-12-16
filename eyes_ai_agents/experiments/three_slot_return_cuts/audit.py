import itertools
import json
import re

from cuts import strengthen
from run_cuts import HERE, PREV, ROOT, base_encode, cnf_hash, symbolic


def physical_check():
    triples = distinct = 0
    for a, b, c in itertools.product(range(3), range(5), range(7)):
        chart = [0, a, b, c]
        for u, v, w in itertools.product(range(4), repeat=3):
            ct = symbolic.physical(range(9), [u, v, w], chart)
            found = (u == v and chart[v] == 2 * w + 1) or (v == w and chart[v] == 2 * u + 2)
            assert (ct[0] == ct[2]) == found
            triples += 1
        for word in itertools.permutations(range(4)):
            assert len(set(symbolic.physical(range(9), word, chart))) == 4
            distinct += 1
    return {"triples": triples, "all_distinct_words": distinct}


if __name__ == "__main__":
    path = HERE / "result.json"
    result = symbolic.read(path)
    for relative, digest in result["hashes"].items():
        assert symbolic.sha(ROOT / relative) == digest
    stored = symbolic.read(PREV / "result.json")
    source = stored["source"]
    rows = symbolic.read(symbolic.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    controls = physical_check()
    receipt = {"status": "PASS", "result_sha256": symbolic.sha(path), "literal_checks": controls, "cases": {}}
    for tag in ("pinned", "blind", "eyes"):
        row = result[tag]
        for filename, digest in row["files"].items():
            assert symbolic.sha(HERE / filename) == digest
        body = rows["E2"][3:118] if tag == "eyes" else source["body"]
        pinned = source["word"] if tag == "pinned" else None
        top, cnf, *extra = base_encode(body, 4, symbolic.WINDOW, 37, pinned, source["chart"] if pinned else None)
        digest = cnf_hash(top, cnf)
        assert digest == stored[tag]["files"][tag + ".cnf"] == result["metadata"][tag]["base_sha256"]
        size = len(cnf)
        n, clauses, _, _, _, events = strengthen(body, top, cnf, *extra)
        assert len(clauses) - size == result["metadata"][tag]["clauses_added"]
        assert events == result["metadata"][tag]["events"]
        assert cnf_hash(n, clauses) == row["files"]["cuts_" + tag + ".cnf"]
        log = (HERE / ("cuts_" + tag + ".log")).read_text(encoding="utf-8")
        log = re.sub(r"\x1b\[[0-9;]*m", "", log)
        markers = re.findall(r"^s (\w+)\s*$", log, re.M)
        assert markers == ([] if row["status"] == "UNKNOWN_OUTER" else [row["status"]])
        workers = re.findall(r"^c\| K(\d+)\s+\| (\d+)\s+\| \d+\s+\| \d+\s+\| (\d+)\s+\|", log, re.M)
        if markers:
            assert {int(w) for w, _, _ in workers} == set(range(12))
        summary = receipt["cases"][tag] = {"status": row["status"], "events": events,
                                            "active": sum(int(c) > 0 and int(d) > 0 for _, c, d in workers),
                                            "clauses_added": len(clauses) - size}
        if "witness" in row:
            values = {int(v) for ll in log.splitlines() if ll.startswith("v ")
                      for v in ll[2:].split()} - {0}
            assert len(values) == n and all(values.intersection(c) for c in clauses)
            symbolic.verify(row["witness"], body)
            summary["replayed"] = {"cells": 115, "ties": 30}
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
