"""Ceiling on individual held-out edge predictions with a free label permutation."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = {
    "H3": ("E4", 68, "W4", 71, 34),
    "H5": ("W1", 29, "E2", 34, 28),
    "W1S": ("W1", 33, "W1", 63, 33),
    "H1": ("E2", 39, "E2", 74, 32),
    "H6": ("W1", 60, "E2", 70, 27),
}


def eligible(x, y, known):
    # At least three freely permutable labels. A forced bijection must
    # commute with all their transpositions on the orbit of the forced edge.
    return x == y or (x in known and y in known)


def calibrate():
    # For every possible planted map on five points, enumerate its whole
    # conjugacy orbit under relabelings fixing 0 and 1. Check both the upper
    # bound and that some map attains forceability for each eligible pair.
    labels = range(5)
    known = {0, 1}
    seen = set()
    for p in itertools.permutations(labels):
        outputs = [set() for _ in labels]
        for tail in itertools.permutations((2, 3, 4)):
            rename = (0, 1) + tail
            for x in labels:
                outputs[rename[x]].add(rename[p[x]])
        for x, ys in enumerate(outputs):
            if len(ys) == 1:
                seen.add((x, next(iter(ys))))
    assert seen == {(x, y) for x in labels for y in labels if eligible(x, y, known)}


def analyze(corpus, names):
    maps = {}
    for name in names:
        a, i, b, j, length = WINDOWS[name]
        edges = Counter(zip(corpus[a][i:i+length], corpus[b][j:j+length]))
        assert sum(edges.values()) == length
        assert len(edges) == len(dict(edges)) == len({y for x, y in edges})
        maps[name] = edges
    known = {v for edges in maps.values() for edge, n in edges.items()
             if n > 1 for v in edge}
    assert 83 - len(known) >= 3
    rows = {}
    for name, edges in maps.items():
        singles = [(x, y) for (x, y), n in edges.items() if n == 1]
        rows[name] = {"singleton_edges": len(singles),
                      "eligible": [e for e in singles if eligible(*e, known)]}
    return {"anchored_labels": len(known), "rows": rows}


if __name__ == "__main__":
    calibrate()
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)["full"]
    assert sum(map(len, corpus.values())) == 1036
    print(json.dumps({"corpus_sha256": hashlib.sha256(raw).hexdigest(),
                      "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      "coordinates": "zero-based, header-inclusive, half-open",
                      "windows": WINDOWS,
                      "two": analyze(corpus, ["H3", "H5"]),
                      "four": analyze(corpus, ["H5", "W1S", "H1", "H6"])}, indent=2))
