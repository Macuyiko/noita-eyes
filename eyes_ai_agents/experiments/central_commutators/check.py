import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/central_commutators/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
prior = load("experiments/commuting_panel_loops/result.json")["policies"]


def follow(start, word):
    value = start
    for move in word:
        if value not in move:
            return None
        value = move[value]
    return value


for policy, panels in report["policies"].items():
    edges = [(e["from"], e["to"], {int(x): y for x, y in e["map"].items()})
             for e in prior[policy]["edges"]]
    for panel, outcome in panels.items():
        words = [[move] for start, end, move in edges if start == panel == end]
        words.extend([a, b] for start, mid, a in edges if start == panel
                     for mid2, end, b in edges if mid == mid2 and end == panel)
        unique = {}
        for word in words:
            mapping = {x: y for x in range(83) if (y := follow(x, word)) is not None}
            if len(mapping) >= 2:
                unique[tuple(sorted(mapping.items()))] = mapping
        assert len(unique) == outcome["loops"]
        count = 0
        for a, b in combinations(unique.values(), 2):
            comm = [a, b, {v: k for k, v in a.items()}, {v: k for k, v in b.items()}]
            if not any((y := follow(x, comm)) is not None and y != x for x in range(83)):
                continue
            for c in unique.values():
                for x in range(83):
                    u, v = follow(x, comm + [c]), follow(x, [c] + comm)
                    assert u is None or v is None or u == v
                count += 1
        assert outcome["status"] == "NO_SQUARE"
        assert count == outcome["checked"]
print("PASS: independent word-by-word commutator check")
