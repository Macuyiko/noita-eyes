from collections import defaultdict, deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here / "result.json").read_bytes())
for name, digest in saved["hashes"].items():
    assert sha256((root / name).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
windows = json.loads((root / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
for policy, results in saved["results"].items():
    start, gap, trim = map(int, policy.split("_"))
    for k, result in enumerate(results):
        entry, exit_state, output = {}, {}, {}
        links = defaultdict(set)
        observations = defaultdict(list)
        for name, row in rows.items():
            for t in range(start, len(row)):
                context = tuple(row[max(start, t-k):t])
                cell = name, t
                entry[cell] = context
                exit_state[cell] = (context + (row[t],))[-k:] if k else ()
                output[cell] = row[t]
                observations[context, row[t]].append(cell)
        ties = [[(a, p + d), (b, q + d)] for i, (a, p, b, q, n) in enumerate(windows)
                if not trim or i not in (1, 2) for d in range(trim, n)]
        ties.extend([[(name, t + d + (2 if name == "W1" and d >= gap else 0))
                      for name, t in (("E2", 45), ("E2", 80), ("W1", 40), ("W1", 70))]
                     for d in range(trim, 24)])
        for group in [*ties, *observations.values()]:
            for a, b in zip(group, group[1:]):
                links[a].add(b)
                links[b].add(a)
        remaining = set(entry)
        forward, reverse = set(), set()
        while remaining:
            seed = remaining.pop()
            queue = deque([seed])
            component = [seed]
            while queue:
                cell = queue.popleft()
                for other in links[cell] & remaining:
                    remaining.remove(other)
                    queue.append(other)
                    component.append(other)
            for a, b in combinations(component, 2):
                if entry[a] == entry[b] and output[a] != output[b]:
                    forward.add(frozenset((a, b)))
                if entry[a] != entry[b] and exit_state[a] == exit_state[b]:
                    reverse.add(frozenset((a, b)))
        for kind, pairs in (("forward", forward), ("reverse", reverse)):
            witness = result[kind]
            assert bool(witness) == bool(pairs)
            if witness:
                assert frozenset(map(tuple, witness)) in pairs
print("PASS: independent component and pair audit of all 1104 cases")
