import itertools
import json
import re

from pysat.solvers import Solver

import boolean
from check import HERE, ROOT, check_set, read, sha


def normalize(word):
    seen = {}
    return tuple(seen.setdefault(value, len(seen)) for value in word)


def tiny_cases():
    original = boolean.WINDOWS
    checked = 0
    for recipe in ([0, 0, 1], [0, 0, 2], [0, 1, 2]):
        for a, b, length in ((0, 3, 2), (1, 3, 1), (0, 2, 2)):
            boolean.WINDOWS = ((("E2", a + 3), ("E2", b + 3), length),)
            expected = set()
            for word in itertools.product(range(3), repeat=5):
                if word[a:a + length] != word[b:b + length]:
                    continue
                slots, result = list(range(7)), []
                for u in word:
                    h, t, s = 2 * u + 1, 2 * u + 2, recipe[u]
                    result.append(slots[h])
                    previous = slots[:]
                    slots[h] = previous[s]
                    slots[t] = previous[h]
                    slots[s] = previous[t]
                expected.add(normalize(result))
            for pattern in sorted({normalize(x) for x in itertools.product(range(5), repeat=5)}):
                _, clauses, _, _ = boolean.encode(pattern, recipe, None)
                with Solver(name="g4", bootstrap_with=clauses) as s:
                    assert s.solve() == (pattern in expected), (recipe, a, b, length, pattern)
                checked += 1
    boolean.WINDOWS = original
    return checked


def full_cases():
    result = read(HERE / "boolean.json")
    for path, digest in result["hashes"].items():
        assert sha(ROOT / path) == digest
    truth = read(HERE / "result.json")["cases"][0]["source"]
    assert result["planted_body_sha256"] == truth["sha256"]
    witness = read(HERE.parent / "three_slot_three_attachments/witness.json")
    assert ("eyes" in result) == (result["blind"]["verdict"] == "SATISFIABLE")
    out = {}
    for tag in ("pinned", "blind", "eyes"):
        if tag not in result:
            out[tag] = {"verdict": "UNRUN"}
            continue
        row = result[tag]
        for name, digest in row["files"].items():
            assert sha(HERE / name) == digest
        native = (HERE / ("boolean_" + tag + ".log")).read_text(encoding="utf-8")
        native = re.sub(r"\x1b\[[0-9;]*m", "", native)
        assert re.findall(r"^s (\w+)\s*$", native, re.M) == [row["verdict"]]
        workers = {int(w): (int(c), int(d)) for w, c, d in re.findall(
            r"^c\| K(\d+)\s+\| (\d+)\s+\| \d+\s+\| \d+\s+\| (\d+)\s+\|", native, re.M)}
        assert set(workers) == set(range(16)), workers
        audited = out[tag] = {"verdict": row["verdict"],
                              "workers_with_conflicts_and_decisions": sum(c > 0 and d > 0 for c, d in workers.values())}
        if row["verdict"] == "SATISFIABLE":
            ct = truth["bodies"]["E2"] if tag != "eyes" else read(ROOT / "data/corpus.json")["full"]["E2"][3:]
            body = {"E2": ct}
            assert row["replay"] == check_set({"E2": row["panel"]}, witness["recipe"], body, [0])
            vals = {int(v) for line in native.splitlines() if line.startswith("v ")
                    for v in line[2:].split()} - {0}
            assert len(vals) == row["vars"]
            with (HERE / ("boolean_" + tag + ".cnf")).open(encoding="ascii") as stream:
                assert next(stream).strip() == f'p cnf {row["vars"]} {row["clauses"]}'
                count = 0
                for line in stream:
                    clause = [int(v) for v in line.split()]
                    assert clause[-1] == 0 and vals.intersection(clause[:-1])
                    count += 1
                assert count == row["clauses"]
                audited["verified_clauses"] = count
    return out


if __name__ == "__main__":
    evidence = {"status": "PASS", "exhaustive_tiny_projections": tiny_cases(),
                "full": full_cases(), "result_sha256": sha(HERE / "boolean.json")}
    (HERE / "audit_boolean.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))
