"""Independent previous-eye graph replay and bounded seven-color refutation."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def refute(neighbors, limit):
    colors = [-1] * len(neighbors)
    calls = 0

    def search(remaining, used):
        nonlocal calls
        calls += 1
        if calls > 500_000:
            raise RuntimeError("Independent search budget exhausted")
        if not remaining:
            return True
        forbidden = {v: {colors[w] for w in neighbors[v]} - {-1} for v in remaining}
        vertex = max(remaining, key=lambda v: (len(forbidden[v]), len(neighbors[v]), -v))
        for color in range(min(used + 1, limit)):
            if color not in forbidden[vertex]:
                colors[vertex] = color
                if search(remaining - {vertex}, max(used, color + 1)):
                    return True
        colors[vertex] = -1
        return False

    assert not search(set(range(len(neighbors))), 0)
    return calls


saved = json.loads((HERE / "visible.json").read_bytes())
for relative, digest in saved["hashes"].items():
    assert sha256((ROOT / relative).read_bytes()).hexdigest() == digest
rows = json.loads((ROOT / "data/corpus.json").read_bytes())["full"]
windows = json.loads((ROOT / "experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
for gap in (11, 12):
    for trim in (0, 1):
        edges = {tuple(sorted((a, b))) for row in rows.values()
                 for a, b in zip(row[1:], row[2:])}
        ties = [[(a, p + k), (b, q + k)] for i, (a, p, b, q, size) in enumerate(windows)
                if not trim or i not in (1, 2) for k in range(trim, size)]
        ties += [[("E2", 45 + k), ("E2", 80 + k),
                  ("W1", 40 + k + 2 * (k >= gap)), ("W1", 70 + k + 2 * (k >= gap))]
                 for k in range(trim, 24)]
        assert all(t >= 2 for group in ties for _, t in group)
        # The generating ties suffice: a deterministic reversible partial transition
        # that agrees on each tie also agrees on its transitive closure.
        for group in ties:
            for (a, i), (b, j) in combinations(group, 2):
                before = rows[a][i - 1], rows[b][j - 1]
                after = rows[a][i], rows[b][j]
                if after[0] == after[1]:
                    assert before[0] == before[1]
                else:
                    edges.update(tuple(sorted(pair)) for pair in (before, after))
        entry = saved["results"][f"{gap}_{trim}"]
        if not trim:
            assert (26, 26) in edges
            assert rows["E4"][67:69] == [26, 79] and rows["W4"][70:72] == [26, 63]
            assert [("E4", 68), ("W4", 71)] in ties or [("W4", 71), ("E4", 68)] in ties
            print(gap, "full: direct clash")
        else:
            coloring = entry["tests"]["8"]["class"]
            assert len(edges) == entry["edges"]
            assert len(set(coloring)) == 8 and all(coloring[a] != coloring[b] for a, b in edges)
            neighbors = [set() for _ in range(83)]
            for a, b in edges:
                neighbors[a].add(b)
                neighbors[b].add(a)
            print(gap, "trimmed: seven refuted in", refute(neighbors, 7), "nodes")
