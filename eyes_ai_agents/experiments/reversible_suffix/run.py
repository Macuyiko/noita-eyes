from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT / "experiments/finite_permutation_state/run.py"
sys.path.insert(0, str(TIES.parent))
from run import ties


def scan(events, groups):
    parent = {cell: cell for cell in events}

    def find(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    def merge(cells):
        first, *rest = cells
        for cell in rest:
            parent[find(cell)] = find(first)

    by_read = defaultdict(list)
    for cell, (entry, eye, _) in events.items():
        by_read[entry, eye].append(cell)
    for group in [*groups, *by_read.values()]:
        merge(group)
    classes = defaultdict(list)
    for cell in events:
        classes[find(cell)].append(cell)
    forward = None
    reverse = None
    for group in classes.values():
        # Each direction of the partial transition must be a function.
        outgoing = {}
        incoming = {}
        for cell in group:
            entry, eye, exit_state = events[cell]
            earlier = outgoing.setdefault(entry, cell)
            if events[earlier][1:] != (eye, exit_state):
                forward = forward or [earlier, cell]
            earlier = incoming.setdefault(exit_state, cell)
            if events[earlier][0] != entry:
                reverse = reverse or [earlier, cell]
    return {"forward": forward, "reverse": reverse}


def main():
    toy = {0: ((0,), 1, (1,)), 1: ((1,), 1, (1,))}
    assert scan(toy, [[0, 1]]) == {"forward": None, "reverse": [0, 1]}
    toy[1] = ((1,), 0, (0,))
    assert scan(toy, [[0, 1]]) == {"forward": None, "reverse": None}
    source = ROOT / "data/corpus.json"
    rel = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    windows = json.loads(rel.read_bytes())["maximal"]
    results = {}
    for start, gap, trim in product((0, 1), (11, 12), (False, True)):
        groups = ties(windows, gap, trim)
        outcomes = []
        for k in range(max(map(len, rows.values())) + 1):
            events = {}
            for name, row in rows.items():
                padded = [-1] * k + row[start:]
                for t, eye in enumerate(row[start:]):
                    events[name, t + start] = (tuple(padded[t:t+k]), eye, tuple(padded[t+1:t+k+1]))
            outcomes.append(scan(events, groups))
        results[f"{start}_{gap}_{int(trim)}"] = outcomes
        print(start, gap, trim, [(k, v) for k, v in enumerate(outcomes[:5])],
              "passing depths", sum(not any(v.values()) for v in outcomes))
    paths = (source, rel, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps(dict(results=results, hashes=hashes)) + "\n")


if __name__ == "__main__":
    main()
