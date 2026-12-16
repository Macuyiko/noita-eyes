import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/seam_edge_prediction/result.json")
for p, digest in report["hashes"].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
gaps = load("experiments/relative_support_gap/result.json")["answers"]
for name, cases in report["results"].items():
    item, = gaps[name]
    a, b, d, lo, hi, start, stop = item["windows"]
    assert rows[a][stop] == rows[a][70] == 4
    assert rows[b][stop + d] == 72 and rows[b][70 + d] == 60
    assert start <= 70 < stop
    for case in cases:
        assert [r["status"] for r in case["answers"]] == ["sat", "sat", "sat", "unsat", "unsat"]
        for answer in case["answers"]:
            if answer["status"] != "sat":
                continue
            deck = answer["deck"]
            aa, bb = answer["ops"]
            assert sorted(deck) == list(range(83))
            assert all(op[op[c]] == c for op in (aa, bb) for c in range(83))
            before = dict(enumerate(deck))
            after = dict(zip(aa, (deck[c] for c in bb)))
            for side, x, y, same in answer["probes"]:
                assert ((before if side == "before" else after)[x] == y) == same
            assert all(before[rows[a][i]] == rows[b][i + d] for i in range(lo, hi))
            assert all(after[rows[a][i]] == rows[b][i + d] for i in range(start, stop))
print("PASS: every SAT edge witness and direct right-edge conflict")
