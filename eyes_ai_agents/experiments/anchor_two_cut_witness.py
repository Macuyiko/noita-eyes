"""Fit two relative translations in one relabeled circle. Positive witnesses only."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from anchor_prediction_symmetry import ROOT, WINDOWS


def build(edges, cut):
    graph = defaultdict(list)
    for x, y, window in edges:
        step = (1, cut)[window]
        graph[x].append((y, step))
        graph[y].append((x, -step))
    components = []
    seen = set()
    for root in graph:
        if root in seen:
            continue
        offsets = {root: 0}
        stack = [root]
        while stack:
            x = stack.pop()
            for y, step in graph[x]:
                pos = (offsets[x] + step) % 83
                if y in offsets and offsets[y] != pos:
                    return
                if y not in offsets:
                    offsets[y] = pos
                    stack.append(y)
        if len(set(offsets.values())) < len(offsets):
            return
        seen.update(offsets)
        components.append(offsets)
    return sorted(components, key=len, reverse=True)


def fit(anchors, probes, pattern):
    edges = anchors + [e for e, value in zip(probes, pattern) if value]
    rng = random.Random(1830)
    for cut in range(83):
        pieces = build(edges, cut)
        if pieces is None:
            continue
        for attempt in range(100):
            q = {}
            for piece in pieces:
                used = set(q.values())
                shifts = [s for s in range(83)
                          if all((t + s) % 83 not in used for t in piece.values())]
                if not shifts:
                    break
                shift = rng.choice(shifts)
                q.update({x: (t + shift) % 83 for x, t in piece.items()})
            else:
                remaining = iter(sorted(set(range(83)) - set(q.values())))
                chart = [q[x] if x in q else next(remaining) for x in range(83)]
                assert sorted(chart) == list(range(83))
                deck = sorted(range(83), key=chart.__getitem__)
                def image(x, window):
                    return deck[(deck.index(x) + (1, cut)[window]) % 83]
                assert all(image(x, w) == y for x, y, w in anchors)
                outputs = [image(x, w) for x, _, w in probes]
                if [out == y for out, (_, y, _) in zip(outputs, probes)] == pattern:
                    return {"cuts": [1, cut], "deck": deck, "outputs": outputs,
                            "deck_sha256": hashlib.sha256(bytes(deck)).hexdigest()}
    return None


if __name__ == "__main__":
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)["full"]
    anchors = []
    for w, name in enumerate(("H3", "H5")):
        a, i, b, j, n = WINDOWS[name]
        counts = Counter(zip(corpus[a][i:i+n], corpus[b][j:j+n]))
        anchors.extend((x, y, w) for (x, y), count in counts.items() if count > 1)
    probes = [(13, 60, 0), (13, 63, 1)]
    print(json.dumps({"corpus_sha256": hashlib.sha256(raw).hexdigest(),
                      "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      "anchors": anchors, "probes": probes,
                      "witnesses": {str((a,b)): fit(anchors, probes, [a,b])
                                    for a in (False, True) for b in (False, True)}}))
