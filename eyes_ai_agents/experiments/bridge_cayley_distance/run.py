from collections import defaultdict
import hashlib
from itertools import permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def distance(a, b):
    inverse = {v: k for k, v in enumerate(a)}
    unseen = set(range(len(a)))
    cycles = 0
    while unseen:
        x = min(unseen)
        while x in unseen:
            unseen.remove(x)
            x = inverse[b[x]]
        cycles += 1
    return len(a) - cycles


def optimum(a, b, size):
    graph = defaultdict(dict)
    maps = [a.copy(), b.copy()]

    def add(source, target, color):
        maps[color][source] = target
        graph[0, source][color] = (1, target)
        graph[1, target][color] = (0, source)

    for color, mapping in enumerate((a, b)):
        for x, y in mapping.items():
            add(x, y, color)
    todo = {(side, i) for side in range(2) for i in range(size)}
    closed = 0
    paths = [[], [], []]
    while todo:
        pending = [min(todo)]
        nodes = set()
        while pending:
            u = pending.pop()
            if u in todo:
                todo.remove(u)
                nodes.add(u)
                pending.extend(graph[u].values())
        missing = [(u, c) for u in sorted(nodes) for c in range(2) if c not in graph[u]]
        if not missing:
            closed += 1
        else:
            assert len(missing) == 2
            x, y = [u[0] for u, _ in missing]
            paths[2 if x != y else x].append(missing)
    assert len(paths[0]) == len(paths[1])
    for ends in paths[2]:
        ((_, x), i), ((_, y), j) = ends
        assert i == j
        add(x, y, i)
    for left, right in zip(paths[0], paths[1], strict=True):
        for ((_, x), i), ((_, y), j) in zip(sorted(left, key=lambda e: e[1]),
                                             sorted(right, key=lambda e: e[1]), strict=True):
            assert i == j
            add(x, y, i)
    witness = [[mapping[i] for i in range(size)] for mapping in maps]
    minimum = size - closed - len(paths[2]) - len(paths[0])
    assert distance(*witness) == minimum
    return dict(closed=closed, paths=list(map(len, paths)), minimum=minimum, witness=witness)


def main():
    perms = list(permutations(range(3)))
    partials = [{i: p[i] for i in range(3) if mask >> i & 1}
                for p in perms for mask in range(8)]
    for a, b in product(partials, repeat=2):
        oracle = min(distance(x, y) for x, y in product(perms, repeat=2)
                     if all(x[i] == j for i, j in a.items()) and all(y[i] == j for i, j in b.items()))
        assert optimum(a, b, 3)["minimum"] == oracle
    files = ["data/corpus.json", "experiments/three_panel_seam/result.json"]
    corpus, bridge = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036

    def cards(window):
        a, b, lo, hi, d = window
        return {rows[a][t]: rows[b][t + d] for t in range(lo, hi)}

    result = {}
    for left, right in zip(bridge["left"], bridge["right"], strict=True):
        key = "/".join(left[:2])
        result[key] = optimum(cards(left), cards(right), 83)
        print(key, result[key]["minimum"], result[key]["closed"], result[key]["paths"])
    files += ["experiments/bridge_cayley_distance/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=result)) + "\n")


if __name__ == "__main__":
    main()
