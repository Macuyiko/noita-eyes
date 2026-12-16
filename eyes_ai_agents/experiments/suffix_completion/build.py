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


def matching(labels, forced, blocked):
    reserved = set(forced.values())
    available = {a: [c for c in labels if c not in reserved and (a, c) not in blocked]
                 for a in labels if a not in forced}
    assigned = {}

    def augment(a, visited):
        for c in available[a]:
            if c in visited:
                continue
            visited.add(c)
            if c not in assigned or augment(assigned[c], visited):
                assigned[c] = a
                return True
        return False

    for a in sorted(available, key=lambda x: (len(available[x]), x)):
        if not augment(a, set()):
            raise ValueError("Matching failure")
    return {**forced, **{a: c for c, a in assigned.items()}}


def key_for(rows, groups, width):
    edge = {(name, t): tuple(row[t-2:t+1]) for name, row in rows.items()
            for t in range(3, len(row))}
    parent = {e: e for e in edge.values()}

    def find(e):
        while e != parent[e]:
            e = parent[e]
        return e

    for group in groups:
        for cell in group[1:]:
            parent[find(edge[cell])] = find(edge[group[0]])
    classes = defaultdict(set)
    for e in parent:
        classes[find(e)].add(e)
    incidence = defaultdict(list)
    for rep, members in classes.items():
        for a, b, c in members:
            incidence[0, a, b].append(rep)
            incidence[1, b, c].append(rep)
    neighbors = {rep: set() for rep in classes}
    for reps in incidence.values():
        assert len(reps) == len(set(reps))
        for u, v in combinations(reps, 2):
            neighbors[u].add(v)
            neighbors[v].add(u)

    colors = {}
    counts = [0] * width
    for rep in sorted(classes, key=lambda x: (-len(neighbors[x]), x)):
        unavailable = {colors[v] for v in neighbors[rep] if v in colors}
        color = min((i for i in range(width) if i not in unavailable),
                    key=lambda i: (counts[i], i))
        colors[rep] = color
        counts[color] += len(classes[rep])

    fixed = defaultdict(dict)
    for a, b, c in parent:
        fixed[b, colors[find((a, b, c))]][a] = c
    table = []
    for b in range(83):
        labels = [i for i in range(83) if i != b]
        blocked = {(a, c) for u in range(width) for a, c in fixed[b, u].items()}
        outputs = []
        for u in range(width):
            completed = matching(labels, fixed[b, u], blocked)
            blocked.update(completed.items())
            outputs.append([completed.get(a, -1) for a in range(83)])
        table.append(outputs)
    return table


def main():
    labels = range(4)
    for u in labels:
        forced = {0: u, 2: (2 + u) % 4}
        blocked = {(a, c) for a, c in product(labels, repeat=2) if c != (a+u) % 4}
        assert matching(labels, forced, blocked) == {a: (a+u) % 4 for a in labels}
    try:
        matching(range(2), {}, {(0, 0), (1, 0)})
    except ValueError:
        pass
    else:
        raise AssertionError("Expected damaged control failure")
    source = ROOT / "data/corpus.json"
    rel = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    assert all(row[1:3] == [66, 5] for row in rows.values())
    windows = json.loads(rel.read_bytes())["maximal"]
    output = {}
    for gap, trim in product((11, 12), (False, True)):
        key = key_for(rows, ties(windows, gap, trim), 37)
        frozen = sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest()
        output[f"{gap}_{int(trim)}"] = {"key": key, "key_sha256": frozen}
        print(gap, trim, frozen, flush=True)
    paths = (source, rel, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps({"keys": output, "hashes": hashes}) + "\n")


if __name__ == "__main__":
    main()
