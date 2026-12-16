"""Exhaustive projective embedding of three observed partial bijections."""
import hashlib
import json
from pathlib import Path
import random
from time import perf_counter

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INF = 83
ANCHOR = (70, 61, 77)
INV = np.array([0] + [pow(i, -1, 83) for i in range(1, 83)])
VECTORS = np.array([(x, 1) for x in range(83)] + [(1, 0)])


@njit
def frame(u, v, w):
    a, c = VECTORS[u]
    b, d = VECTORS[v]
    x, y = VECTORS[w]
    left = (x*d - y*b) % 83
    right = (a*y - c*x) % 83
    return a*left % 83, b*right % 83, c*left % 83, d*right % 83


@njit
def fill(matrix, out):
    a, b, c, d = matrix
    for x in range(84):
        u, v = VECTORS[x]
        den = (c*u + d*v) % 83
        y = ((a*u + b*v) * INV[den]) % 83 if den else INF
        out[0, x] = y
        out[1, y] = x


@njit
def actions():
    first = np.empty((82, 2, 84), np.int8)
    second = np.empty((84*83*82, 2, 84), np.int8)
    i = j = 0
    for u in range(84):
        for v in range(84):
            if v == u:
                continue
            for w in range(84):
                if w == u or w == v:
                    continue
                fill(frame(u, v, w), second[i])
                if u == 0 and v == 1:
                    first[j] = second[i]
                    j += 1
                i += 1
    return first, second


def forest(maps, seed):
    adjacency = {}
    for color, edges in enumerate(maps):
        for a, b in edges:
            adjacency.setdefault(a, []).append((b, 2*color))
            adjacency.setdefault(b, []).append((a, 2*color+1))
    remaining = set(adjacency)
    parts = []
    while remaining:
        root = seed if not parts else min(remaining)
        vertices = [root]
        remaining.remove(root)
        tree, checks = [], []
        for a in vertices:
            for b, op in adjacency[a]:
                if b in remaining:
                    remaining.remove(b)
                    vertices.append(b)
                    tree.append((a, b, op))
                elif op % 2 == 0:
                    checks.append((a, b, op))
        as_array = lambda edges: np.array(edges, dtype=np.int64).reshape(-1, 3)
        parts.append((root, as_array(tree), as_array(checks), set(vertices)))
    return parts


@njit
def propagate(tree, checks, generators, coord, used, stamp):
    for a, b, op in tree:
        y = generators[op//2, op%2, coord[a]]
        if used[y] == stamp:
            return False
        used[y] = stamp
        coord[b] = y
    for a, b, op in checks:
        if generators[op//2, op%2, coord[a]] != coord[b]:
            return False
    return True


@njit
def scan(a_action, b_actions, ab_tree, ab_checks, forced, tree, checks):
    generators = np.empty((3, 2, 84), np.int8)
    generators[0] = a_action
    coord = np.empty(84, np.int8)
    used = np.zeros(84, np.int64)
    hits = []
    core_passes = 0
    for j in range(len(b_actions)):
        generators[1] = b_actions[j]
        stamp = 2*j+1
        coord[70] = INF
        used[INF] = stamp
        if not propagate(ab_tree, ab_checks, generators, coord, used, stamp):
            continue
        assert coord[61] == 0 and coord[77] == 1
        core_passes += 1
        # The three forced edges start at infinity, zero and one.
        fill(frame(coord[forced[0]], coord[forced[1]], coord[forced[2]]), generators[2])
        used[INF] = stamp+1
        if propagate(tree, checks, generators, coord, used, stamp+1):
            hits.append((j, coord[forced[0]], coord[forced[1]], coord[forced[2]]))
    return core_passes, hits


def solve(maps, first, second):
    root, ab_tree, ab_checks, ab_nodes = forest(maps[:2], ANCHOR[0])[0]
    assert all(x in ab_nodes for x in ANCHOR)
    forced = [dict(maps[2])[a] for a in ANCHOR]
    assert all(b in ab_nodes for b in forced)
    parts = forest(maps, root)
    _, tree, checks, _ = parts[0]
    generators = np.empty((3, 2, 84), np.int8)
    counts = dict(a_actions=0, ab_passes=0, main_component_passes=0)

    def finish(index, assigned, taken):
        if index == len(parts):
            return assigned
        start, tree, checks, nodes = parts[index]
        options = [INF] if index == 0 else range(84)
        for x in options:
            if x in taken:
                continue
            coord = np.empty(84, np.int8)
            used = np.zeros(84, np.int64)
            for y in taken:
                used[y] = 1
            coord[start] = x
            used[x] = 1
            if propagate(tree, checks, generators, coord, used, 1):
                new = {v: int(coord[v]) for v in nodes}
                result = finish(index+1, assigned | new, taken | set(new.values()))
                if result is not None:
                    return result
        return None

    for a_action in first:
        counts["a_actions"] += 1
        passed, hits = scan(a_action, second, ab_tree, ab_checks,
                            np.array(forced), tree, checks)
        counts["ab_passes"] += passed
        counts["main_component_passes"] += len(hits)
        for j, u, v, w in hits:
            generators[0] = a_action
            generators[1] = second[j]
            fill(frame(u, v, w), generators[2])
            assigned = finish(0, {}, set())
            if assigned is not None:
                frames = [g[0, list((INF, 0, 1))].tolist() for g in generators]
                return dict(status="SAT", counts=counts, coordinates=assigned, frames=frames)
    return dict(status="UNSAT", counts=counts)


def observed(rows, boundary):
    copies = (("E2",45), ("E2",80), ("W1",40), ("W1",70))
    blocks = [[rows[n][s+k+2*(n=="W1" and k>=boundary)] for k in range(24)]
              for n,s in copies]
    return [list(dict(zip(blocks[0], b)).items()) for b in blocks[1:]]


def planted():
    rng = random.Random(1831)
    points = list(range(83))
    rng.shuffle(points)
    labels = dict(zip(range(83), points))
    for x, key in zip((0, 1, 2), ANCHOR):
        other = next(i for i, v in labels.items() if v == key)
        labels[other], labels[x] = labels[x], labels[other]
    # Three translations, distinct and with both ends of all three forced
    # edges in the anchor's first-two-generator component.
    return [[(labels[x], labels[x+k]) for x in range(19)] for k in (1, 2, 3)]


def replay(maps, witness):
    coords = witness["coordinates"]
    assert set(coords) == {v for group in maps for pair in group for v in pair}
    assert len(set(coords.values())) == len(coords)
    assert tuple(coords[a] for a in ANCHOR) == (INF, 0, 1)

    def det(x, y):
        a, b = (1, 0) if x == INF else (x, 1)
        c, d = (1, 0) if y == INF else (y, 1)
        return (a*d - b*c) % 83

    for edges, (u, v, w) in zip(maps, witness["frames"]):
        assert len({u,v,w}) == 3
        for a, b in edges:
            x, y = coords[a], coords[b]
            assert (det(y, v)*det(w, u)*det(x, INF)
                    + det(y, u)*det(w, v)*det(x, 0)) % 83 == 0


def main():
    import sys
    source = ROOT / "data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    frozen = ROOT / "experiments/projective_eye_maps/result.json"
    old = json.loads(frozen.read_bytes())["results"]
    case = sys.argv[1]
    if case == "planted":
        maps = planted()
    else:
        maps = observed(rows, int(case))
        assert json.loads(json.dumps(maps)) == old["caboose"+case]["maps"]
    assert all(len(edges) == len(set(a for a,b in edges)) ==
               len(set(b for a,b in edges)) == 19 for edges in maps)
    start = perf_counter()
    result = solve(maps, *actions())
    if result["status"] == "SAT":
        replay(maps, result)
    assert case != "planted" or result["status"] == "SAT"
    result.update(seconds=perf_counter()-start, case=case, maps=maps,
                  hashes={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (source, frozen, HERE/"PLAN.md", Path(__file__))})
    (HERE / ("result_"+case+".json")).write_text(json.dumps(result, indent=2)+"\n")
    print(case, result["status"], result["counts"], result["seconds"], flush=True)


if __name__ == "__main__":
    main()
