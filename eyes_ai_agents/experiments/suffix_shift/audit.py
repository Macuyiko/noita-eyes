from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here / "result.json").read_bytes())
for filename, digest in result["hashes"].items():
    assert sha256((root / filename).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
pairs = defaultdict(dict)
for panel, row in rows.items():
    for t in range(3, len(row)):
        a, b, c = row[t-2:t+1]
        pairs[b, c][a] = (panel, t)
for (b, c), witnesses in pairs.items():
    ranks = {a - (a > b) for a in witnesses}
    width = min(max((a - origin) % 82 for a in ranks) + 1 for origin in range(82))
    if width == 43:
        print(b, c, witnesses, sorted(ranks), width)
        assert max(ranks) - min(ranks) >= 42
        break
else:
    raise AssertionError("No raw 43-slot certificate")
