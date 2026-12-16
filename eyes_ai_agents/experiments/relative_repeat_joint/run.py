"""Exact observed-path tests for a common relative-feedback chart."""

import hashlib
import json
from collections import deque
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P = 83


@njit
def root(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


@njit
def union(parent, size, x, y):
    if parent[x] < 0:
        parent[x] = x
        size[x] = 1
    if parent[y] < 0:
        parent[y] = y
        size[y] = 1
    a, b = root(parent, x), root(parent, y)
    if a == b:
        return
    if size[a] < size[b]:
        a, b = b, a
    parent[b] = a
    size[a] += size[b]


@njit
def add_edges(parent, size, domain, image, width):
    visited = 0
    for a in range(len(domain)):
        for b in range(len(domain)):
            if b == a:
                continue
            for c in range(len(domain)):
                if c == a or c == b:
                    continue
                x = (domain[a]*P+domain[b])*P+domain[c]
                y = (image[a]*P+image[b])*P+image[c]
                if width == 3:
                    union(parent, size, x, y)
                    visited += 1
                    continue
                for d in range(len(domain)):
                    if d != a and d != b and d != c:
                        union(parent, size, x*P+domain[d], y*P+image[d])
                        visited += 1
    return visited


@njit
def signatures(parent, active, width):
    found = np.empty(len(active), dtype=np.int64)
    scale = P**(width-1)
    for i, a in enumerate(active):
        found[i] = np.int64(root(parent, a))*scale+a//P
    return found


def digits(value, width):
    return tuple(int(value//P**j % P) for j in range(width-1, -1, -1))


def witness(maps, start, goal):
    adjacency = [(name, signs) for name, forward in maps.items()
                 for signs in (forward, {y: x for x, y in forward.items()})]
    todo = deque([(start, [])])
    seen = {start}
    while todo:
        x, path = todo.popleft()
        if x == goal:
            return path
        for j, (name, direction) in enumerate(adjacency):
            y = tuple(direction.get(a, -1) for a in x)
            if -1 not in y and y not in seen:
                todo.append((y, path+[[name, 1 if j%2 == 0 else -1, list(y)]]))
                seen.add(y)
    raise AssertionError("Union was missing a path")


def layers(groups, width):
    cells = P**width
    parent = np.full(cells, -1, dtype=np.int32)
    size = np.zeros(cells, dtype=np.int32)
    maps = {}
    records = {}
    for name, additions in groups.items():
        edges = {}
        for label, relation in additions.items():
            assert len(set(relation.values())) == len(relation)
            forward = np.array(sorted(relation.items()), dtype=np.int64)
            edges[label] = add_edges(parent, size, forward[:, 0], forward[:, 1], width)
        maps.update(additions)
        active = np.flatnonzero(parent >= 0)
        keys = signatures(parent, active, width)
        order = np.argsort(keys, kind="stable")
        candidates = np.flatnonzero(keys[order[:-1]] == keys[order[1:]])
        path = None
        if len(candidates):
            j = candidates[0]
            start, goal = [digits(active[k], width) for k in order[j:j+2]]
            assert start[:-1] == goal[:-1] and start[-1] != goal[-1]
            path = dict(start=start, goal=goal, steps=witness(maps, start, goal))
        records[name] = dict(active=len(active), edges=edges, components=int(np.count_nonzero(size[active] > 0)
                             - np.count_nonzero(parent[active] != active)), witness=path)
        print(width, name, len(active), "contradiction" if path else "no word", flush=True)
    return records


def map_of(a, b):
    pairs = set(zip(a, b, strict=True))
    mapping = dict(pairs)
    assert len(pairs) == len(mapping) == len(set(mapping.values()))
    return mapping


def actual_groups(rows, dim):
    early = [("W1", 34), ("W1", 64), ("E2", 39), ("E2", 74)]
    late = [("E4", 68), ("W4", 71), ("E5", 69)]

    def pair_maps(windows, length):
        return {f"{a}{s}-{b}{t}": map_of(rows[a][s:s+length], rows[b][t:t+length])
                for (a, s), (b, t) in combinations(windows, 2)}

    n = 36+dim
    return dict(early=pair_maps(early, 23),
                stutter={"stutter": map_of(rows["E1"][34:n], rows["W1"][34:n])},
                late=pair_maps(late, 30),
                pre={"pre": map_of(rows["W4"][34:67], rows["E5"][33:66])})


def controls(dim):
    # Three maps on the same small raw subset. The last one copies a true
    # map on the determining frame and deliberately changes a probe image.
    domain = range(1, 13)
    first = {a: (2*a+7) % P for a in domain}
    second = ({a: (4*a+1) % P for a in domain} if dim == 2
              else {a: pow(a, -1, P) for a in domain})
    broken = first.copy()
    broken[8], broken[9] = broken[9], broken[8]
    return dict(true={"A": first, "B": second}, corrupt={"C": broken})


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    corpus = json.loads(CORPUS.read_bytes())
    rows = corpus["full"]
    assert sum(len(rows[name]) for name in corpus["names"]) == 1036
    all_rows = {}
    for mode, dim in (("ratio", 2), ("projective", 3)):
        maps = controls(dim)
        calibration = layers(maps, dim+1)
        assert calibration["true"]["witness"] is None and calibration["corrupt"]["witness"]
        target = actual_groups(rows, dim)
        all_rows[mode] = dict(target=layers(target, dim+1), control=calibration)
    result = dict(results=all_rows,
                  hashes={str(p.relative_to(ROOT)): sha(p) for p in (CORPUS, Path(__file__), HERE/"PLAN.md")})
    (HERE/"result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
