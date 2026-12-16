import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here / "result.json").read_bytes())
for name, digest in result["hashes"].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
full = json.loads((root / "data/corpus.json").read_bytes())["full"]
rows = {n: row[1:] for n, row in full.items()}
for t in range(max(map(len, rows.values())) + 1):
    eligible = {n for n, row in rows.items() if t <= len(row)}
    blocks = {n: {n} for n in eligible}
    for (a, s), (b, u) in result["links"]:
        assert s == u
        if t == s:
            assert rows[a][:t] == rows[b][:t]
            merged = blocks[a] | blocks[b]
            for n in merged:
                blocks[n] = merged
    for a, b in combinations(eligible, 2):
        assert (b in blocks[a]) == (rows[a][:t] == rows[b][:t])
assert len(result["cases"]) == 32
assert all(c["matches"] == 0 and c["status"] == "NO_COLLISION" for c in result["cases"])
print("PASS hashes, all pairwise prefix classes and reported branch outcomes")
