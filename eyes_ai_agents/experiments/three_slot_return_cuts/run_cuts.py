import hashlib
import itertools
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.solvers import Solver

from cuts import strengthen


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_symbolic_backbone"
sys.path.insert(0, str(PREV))

import run as symbolic


base_encode = symbolic.encode


def cnf_hash(top, clauses):
    digest = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
    for line in clauses:
        digest.update((" ".join(map(str, line)) + " 0\n").encode("ascii"))
    return digest.hexdigest()


def with_cuts(body, named, windows, limit, pins=None, leaf_recipe=None):
    encoded = base_encode(body, named, windows, limit, pins, leaf_recipe)
    return strengthen(body, *encoded)[:5]


def tiny():
    n = 5
    shapes = list(itertools.product(range(1), range(3), range(5)))
    normalized_rows = {symbolic.normal(row) for row in itertools.product(range(n), repeat=n)}
    projected = set()
    for shape in shapes:
        for attachment in range(7):
            chart = list(shape) + [attachment]
            for word in itertools.product(range(4), repeat=n):
                if word[0] != word[3]:
                    continue
                slots = list(range(9))
                labels = []
                for code in word:
                    h, t, z = 2 * code + 1, 2 * code + 2, chart[code]
                    labels.append(slots[h])
                    slots[h], slots[t], slots[z] = slots[z], slots[h], slots[t]
                assert len(set(labels)) == n if len(set(word)) == n else True
                projected.add(symbolic.normal(labels))
    for row in sorted(normalized_rows):
        _, clauses, _, _, _ = with_cuts(row, 3, (0, 3, 1), 1)
        with Solver(name="g4", bootstrap_with=clauses) as s:
            assert s.solve() == (row in projected)
    return len(normalized_rows)


if __name__ == "__main__":
    previous = PREV / "result.json"
    archived = symbolic.read(previous)
    study = archived["source"]
    rows = symbolic.read(symbolic.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    actual = rows["E2"][3:118]
    word, chart, body = study["word"], study["chart"], study["body"]
    pinned = [("pinned", body, word, chart), ("blind", body, None, None), ("eyes", actual, None, None)]
    metadata = {}
    for label, ct, pins, recipe in pinned:
        core = base_encode(ct, 4, symbolic.WINDOW, 37, pins, recipe)
        parent = cnf_hash(core[0], core[1])
        assert parent == archived[label]["files"][label + ".cnf"]
        before = len(core[1])
        raised = strengthen(ct, *core)
        metadata[label] = {"base_sha256": parent, "clauses_added": len(raised[1]) - before,
                           "events": raised[-1]}
        del core, raised
    refs = (previous, PREV / "encode.py", PREV / "run.py", symbolic.CORPUS,
            HERE / "PLAN.md", HERE / "cuts.py", Path(__file__))
    summary = {"hashes": {p.relative_to(ROOT).as_posix(): symbolic.sha(p) for p in refs},
               "tiny": tiny(), "metadata": metadata}
    symbolic.HERE = HERE
    symbolic.encode = with_cuts
    summary["pinned"] = symbolic.trial("cuts_pinned", body, 30, word, chart)
    assert "witness" in summary["pinned"]
    with ThreadPoolExecutor(max_workers=2) as workers:
        blind = workers.submit(symbolic.trial, "cuts_blind", body, 85)
        eyes = workers.submit(symbolic.trial, "cuts_eyes", actual, 85)
        summary["blind"] = blind.result()
        summary["eyes"] = eyes.result()
    (HERE / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
