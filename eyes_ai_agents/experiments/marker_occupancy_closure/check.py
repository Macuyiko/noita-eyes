from collections import Counter
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/marker_occupancy_closure/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
for policy in load("experiments/xgak_policy_closure/result.json")["policies"]:
    by_cell = {(n, body + 1): i for i, group in enumerate(policy["groups"]) for n, body in group}
    for key, result in report["policies"][policy["name"]].items():
        value = int(key)
        selected = {by_cell[n, t] for n, row in rows.items() for t in range(1, len(row))
                    if row[t] == value and (n, t) in by_cell}
        raw = [(n, t) for n, row in rows.items() for t in range(1, len(row))
               if row[t] == value or by_cell.get((n, t)) in selected]
        assert sorted(raw) == list(map(tuple, result["positions"]))
        assert Counter(n for n, _ in raw) == dict(result["occupancy"])
    assert rows["E1"][32] == rows["E2"][78] == 0
    assert by_cell["E1", 32] == by_cell["E2", 37]
    assert by_cell["E2", 43] == by_cell["E2", 78]
    assert by_cell["E2", 37] != by_cell["E2", 43]
print("PASS: raw closure and two separate forced extra E2 markers")
