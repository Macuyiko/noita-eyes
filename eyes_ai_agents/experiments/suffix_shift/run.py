from collections import defaultdict, deque
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIES = ROOT / "experiments/finite_permutation_state/run.py"
sys.path.insert(0, str(TIES.parent))
from run import ties


def check(edges, modulus):
    graph = defaultdict(list)
    for u, v, w, cell in edges:
        graph[u].append((v, w, cell))
        graph[v].append((u, -w, cell))
    offsets, tree = {}, {}
    bound = {"distinct": 0, "window": 0}
    for seed in graph:
        if seed in offsets:
            continue
        offsets[seed] = 0
        tree[seed] = None
        queue = deque([seed])
        occupied = {}
        shifts = set()
        while queue:
            u = queue.popleft()
            if u[0] == "in":
                shifts.add(offsets[u])
            if u[0] == "out":
                b, c = u[1:]
                slot = b, offsets[u]
                if slot in occupied:
                    return {"collision": [occupied[slot], u]}
                occupied[slot] = u
            for v, w, cell in graph[u]:
                expected = (offsets[u] + w) % modulus
                if v not in offsets:
                    offsets[v] = expected
                    tree[v] = (u, w, cell)
                    queue.append(v)
                elif offsets[v] != expected:
                    def path(node):
                        out = []
                        while tree[node] is not None:
                            prev, step, at = tree[node]
                            out.append((prev, node, step, at))
                            node = prev
                        return out[::-1]
                    return {"cycle": [path(u), (u, v, w, cell), path(v)],
                            "residue": (expected - offsets[v]) % modulus}
        if shifts:
            ordered = sorted(shifts)
            gap = max(b-a for a,b in zip(ordered, ordered[1:] + [ordered[0] + modulus]))
            bound["distinct"] = max(bound["distinct"], len(ordered))
            bound["window"] = max(bound["window"], modulus - gap + 1)
    return bound


def main():
    plant = [(("in", 0), ("out", 1, 2), 3, "a"),
             (("in", 0), ("out", 1, 3), 4, "b"),
             (("in", 1), ("out", 1, 2), 2, "c"),
             (("in", 1), ("out", 1, 3), 3, "d")]
    assert check(plant, 5) == {"distinct": 2, "window": 2}
    assert check(plant[:-1] + [(plant[-1][0], plant[-1][1], 0, "d")], 5)["residue"]
    source = ROOT / "data/corpus.json"
    rel = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    windows = json.loads(rel.read_bytes())["maximal"]
    edges = {(name, t): row[t-2:t+1] for name, row in rows.items() for t in range(3, len(row))}
    results = {}
    for order, gap, trim, family in product(("ascending", "ring"), (11, 12), (0, 1),
                                            ("registered", "caboose", "joint")):
        if family == "registered":
            groups = ties(windows, gap, trim)
            # Recreate registered-only without the additional Caboose groups.
            groups = [[(a, p+d), (b, q+d)] for i, (a,p,b,q,n) in enumerate(windows)
                      if not trim or i not in (1, 2) for d in range(trim,n)]
        elif family == "caboose":
            groups = ties([], gap, trim)
        else:
            groups = ties(windows, gap, trim)
        # Use a zero-difference edge for every hypothesized input equality.
        equations = []
        for group in groups:
            for cell in group[1:]:
                equations.append((("in", *group[0]), ("in", *cell), 0, None))
        for cell, (a, b, c) in edges.items():
            r = a - (a > b) if order == "ascending" else (a-b-1) % 83
            equations.append((("in", *cell), ("out", b, c), r, cell))
        result = check(equations, 82)
        name = f"{order}_{gap}_{trim}_{family}"
        results[name] = result
        print(name, result)
    paths = (source, rel, TIES, HERE / "PLAN.md", Path(__file__))
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE / "result.json").write_text(json.dumps({"results": results, "hashes": hashes}, indent=2) + "\n")


if __name__ == "__main__":
    main()
