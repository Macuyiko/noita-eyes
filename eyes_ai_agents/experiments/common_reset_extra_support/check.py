import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/common_reset_extra_support/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
prior = load("experiments/seam_retained/result.json")["outcomes"]
first = {(n, card): row.index(card, 1) for n, row in rows.items() for card in set(row[1:])}
for name, result in report["branches"].items():
    pool = set()
    for group in prior[name]["groups"]:
        hits = [(n, t + 1, rows[n][t + 1]) for n, t in group if first[n, rows[n][t + 1]] == t + 1]
        if any(sum(n == panel and raw > 1 for n, raw, _ in hits) > 1 for panel in rows):
            pool.update(card for _, _, card in hits)
    assert pool == set(result["pooled"])
    opening, = {row[1] for row in rows.values()}
    assert opening not in pool
    assert result["opening_bonus"] and result["opening"] == [opening]
    assert len(pool) == result["lower"] == 36
print("PASS: pooled first hits and opening-slot refinement")
