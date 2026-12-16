from collections import defaultdict
import hashlib
import json
from pathlib import Path

from run import ROOT, roots_from


def load(path):
    return json.loads((ROOT / path).read_bytes())


report = load("experiments/destination_context_projection/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")
rows = corpus["full"]
states = {(n, t): i for i, (n, t) in enumerate(
    (n, t) for n in corpus["names"] for t in range(1, len(rows[n]) + 1))}
prior = load("experiments/seam_slot_feedback/result.json")["results"]
for name, outcomes in report["results"].items():
    for branch, answer in zip(prior[name], outcomes, strict=True):
        root = roots_from(branch["forward"]["trace"] + branch["inverse"]["trace"],
                          83 * len(states) + 2)
        observations = []
        for n, t in states:
            if t < len(rows[n]):
                x, y = rows[n][t - 1:t + 1]
                key = tuple(v // power % 5 for v in (x, y) for power in (25, 5, 1))
                observations.append((root(83 * states[n, t + 1] + y), key))
        for c in answer["cases"]:
            graph = defaultdict(set)
            seen_context = set()
            for slot, key in observations:
                value = tuple(key[i] for i in range(6) if c["mask"] & (1 << i))
                seen_context.add(value)
                graph[slot].add((value, 0))
                graph[value].add((slot, 0))
            for a, b in answer["edges"]:
                graph[a].add((b, 1))
                graph[b].add((a, 1))
            parity = {}
            ok = True
            for start in graph:
                if start in parity:
                    continue
                pending = [(start, 0)]
                while pending:
                    node, bit = pending.pop()
                    if node in parity:
                        ok = ok and parity[node] == bit
                    else:
                        parity[node] = bit
                        pending.extend((nxt, bit ^ flip) for nxt, flip in graph[node])
            assert ok == c["survives"] and len(seen_context) == c["contexts"]
        assert min(c["mask"].bit_count() for c in answer["cases"] if c["survives"]) == 5
print("PASS: independent mixed equality/inequality graph for every projection")
