import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def required(pair, gap):
    a, b = pair
    residues = ((gap * a + j * (b - a)) % Q for j in range(gap + 1))
    return 1 + min(min(value, Q - value) for value in residues)


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    raw = json.loads(data)
    full = raw["full"]
    assert sum(map(len, full.values())) == 1036
    outcomes = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        evidence = {}
        for panel, row in full.items():
            for i in range(skip, len(row)):
                for j in range(i + 1, len(row)):
                    if row[i] == row[j]:
                        evidence.setdefault(j - i, (panel, i, j, row[i]))
        candidates = []
        categories = Counter()
        for a, b in itertools.combinations(range(1, Q), 2):
            max_width = min(a, Q - b)
            k, lag = max((required((a, b), gap), gap) for gap in evidence)
            if k <= max_width:
                categories[max_width] += 1
                candidates.append([a, b, k, max_width, lag, evidence[lag]])
        print(framing, len(evidence), len(candidates), sum(low <= 23 <= high for _, _, low, high, *_ in candidates),
              dict(sorted(categories.items())[-15:]), flush=True)
        outcomes[framing] = {"lags": evidence, "candidates": candidates}
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "frames": outcomes}
    (HERE / "lag.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
