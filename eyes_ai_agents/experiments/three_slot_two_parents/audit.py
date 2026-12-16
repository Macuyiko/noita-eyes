import itertools
import json
import re
import sys
from pathlib import Path
from unittest.mock import patch

import fit_two as fit


HERE = Path(__file__).resolve().parent
BACKBONES = {"siblings": [0, 0], "head_chain": [0, 1], "tail_chain": [0, 2]}


def verify(deck, word, recipe, ct):
    assert len(recipe) == 41 and sorted(deck) == list(range(83))
    assert all(0 <= s < 5 for s in recipe)
    book = []
    for u, s in enumerate(recipe):
        h, t = 2 * u + 1, 2 * u + 2
        assert s not in (h, t)
        perm = list(range(83))
        perm[s], perm[t], perm[h] = t, h, s
        book.append(perm)
    arr = deck[:]
    for u, label in zip(word, ct, strict=True):
        assert arr[2 * u + 1] == label
        arr = [arr[k] for k in book[u]]
    for u, label in zip(reversed(word), reversed(ct), strict=True):
        t = arr.index(label)
        assert t >= 2 and t % 2 == 0 and u == (t - 2) // 2
        restored = [None] * 83
        for i, j in enumerate(book[u]):
            restored[j] = arr[i]
        arr = restored
    assert arr == deck


def normalize(items):
    label = {}
    return tuple(label.setdefault(item, len(label)) for item in items)


def tiny():
    n = 5
    patterns = {normalize(x) for x in itertools.product(range(n), repeat=n)}
    tested = total = 0
    for first, second in ((0, 3), (1, 4)):
        for backbone in BACKBONES.values():
            observed = set()
            for leaf in range(5):
                book = []
                for u, s in enumerate(backbone + [leaf]):
                    perm = list(range(7))
                    h, t = 2 * u + 1, 2 * u + 2
                    perm[t], perm[h], perm[s] = h, s, t
                    book.append(perm)
                for word in itertools.product(range(3), repeat=n):
                    if word[first] != word[second]:
                        continue
                    arr = list(range(7))
                    ct = []
                    for u in word:
                        ct.append(arr[2 * u + 1])
                        arr = [arr[j] for j in book[u]]
                    observed.add(normalize(ct))
            for ct in sorted(patterns):
                model = fit.cp_model.CpModel()
                front = fit.network(model, ct, backbone, "f")
                back = fit.network(model, ct[::-1], [fit.IMAGE[s] for s in backbone], "b")
                for _, arcs, _ in (front, back):
                    model.add(sum(flag for row in arcs for (j, _), flag in row.items() if j == n) <= 1)
                fit.mirror(model, front, back, n)
                with patch.multiple(fit, A=first, B=second, LENGTH=1):
                    fit.repeat(model, front)
                solver = fit.cp_model.CpSolver()
                solver.parameters.num_search_workers = 1
                status = solver.solve(model)
                assert status in (fit.cp_model.OPTIMAL, fit.cp_model.INFEASIBLE)
                assert (status == fit.cp_model.OPTIMAL) == (ct in observed), (first, second, backbone, ct)
                tested += 1
                total += ct in observed
    return {"patterns": tested, "physical_positives": total}


def evaluate(tag):
    local = tag == "local"
    source = HERE / ("local.json" if local else "result.json")
    data = fit.read(source)
    for path, digest in data["hashes"].items():
        assert fit.sha(fit.ROOT / path) == digest
    rows = fit.read(fit.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    begin, end = data["region"] if local else (3, 118)
    ids = data["ties"] if local else [(41 + i, 76 + i) for i in range(30)]
    report = {"status": "PASS", "sha256": fit.sha(source), "checks": {}}
    for name, case in data["cases"].items():
        body = case["source"]
        assert body["recipe"][:2] == BACKBONES[name]
        for i, j in ids:
            assert body["word"][i - begin] == body["word"][j - begin]
        verify(body["deck"], body["word"], body["recipe"], body["body"])
        assert "witness" in case["pinned"]
        assert ("witness" in case["blind"]) == ("eyes" in case)
        check = report["checks"][name] = {}
        for phase in ("pinned", "blind", "eyes"):
            if phase not in case:
                check[phase] = "UNRUN"
                continue
            trial = case[phase]
            log = HERE / (("local_" if local else "") + name + "_" + phase + ".log")
            assert trial["log_sha256"] == fit.sha(log)
            native = log.read_text(encoding="utf-8")
            assert re.findall(r"^status: (\w+)", native, re.M) == [trial["status"]]
            start = re.search(r"Starting search at ([\d.]+)s with (\d+) workers", native)
            check[phase] = {"status": trial["status"], "seconds": trial["seconds"],
                            "search_start": float(start[1]) if start else None}
            if "witness" not in trial:
                continue
            witness = trial["witness"]
            p, recipe = witness["panel"], witness["recipe"]
            assert recipe[:2] == BACKBONES[name]
            assert all(p["word"][i - begin] == p["word"][j - begin] for i, j in ids)
            ct = body["body"] if phase != "eyes" else rows["E2"][begin:end]
            verify(p["deck"], p["word"], recipe, ct)
            check[phase]["replay"] = {"cells": len(ct), "ties": len(ids)}
    return report


if __name__ == "__main__":
    tags = sys.argv[1:] or ["full", "local"]
    checked = {"status": "PASS", "tiny": tiny()}
    for tag in tags:
        checked[tag] = evaluate(tag)
        assert list(checked[tag]["checks"]) == list(BACKBONES)
    filename = "audit_" + "_".join(tags) + ".json"
    (HERE / filename).write_text(json.dumps(checked, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(checked, indent=2))
