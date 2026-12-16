"""Cost of a commuting-square contradiction in additional singleton edges."""
import hashlib
import itertools
import json
import random
from collections import Counter
from functools import lru_cache
from pathlib import Path

from anchor_prediction_symmetry import ROOT, WINDOWS
from anchor_two_cut_witness import fit


@lru_cache(maxsize=None)
def cycle_piece(edges):
    vertices = {v for x,y,w in edges for v in (x,y)}
    for size in range(len(vertices), 84):
        for b in range(size):
            pos = {min(vertices): 0}
            while True:
                before = len(pos)
                for x,y,w in edges:
                    step = (1,b)[w]
                    if x in pos:
                        pos.setdefault(y, (pos[x]+step) % size)
                    if y in pos:
                        pos.setdefault(x, (pos[y]-step) % size)
                if before == len(pos):
                    break
            if len(set(pos.values())) == len(vertices) and all(
                    (pos[x]+(1,b)[w]) % size == pos[y] for x,y,w in edges):
                return size, b, pos
    return 84, None, {}


def independent_orbits(edges):
    parts = []
    for edge in edges:
        x,y,_ = edge
        joined, other = [], []
        for labels, piece in parts:
            (joined if x in labels or y in labels else other).append((labels,piece))
        parts = other + [(set.union({x,y}, *(a for a,_ in joined)),
                          [edge] + [e for _,p in joined for e in p])]
    # Unused cycle positions get remaining anonymous labels. The rest can be
    # fixed under both permutations. Witnesses need at most 83 total slots.
    cycles = [cycle_piece(tuple(sorted(piece))) for _,piece in parts]
    if sum(size for size,_,_ in cycles) > 83:
        return False
    spare = iter(sorted(set(range(83)) - {v for x,y,w in edges for v in (x,y)}))
    maps = [list(range(83)), list(range(83))]
    for size, cut, pos in cycles:
        labels = {p:x for x,p in pos.items()}
        ring = [labels[p] if p in labels else next(spare) for p in range(size)]
        for p,x in enumerate(ring):
            for w,step in enumerate((1,cut)):
                maps[w][x] = ring[(p+step)%size]
    a,b = maps
    assert sorted(a) == sorted(b) == list(range(83))
    assert all(a[b[x]] == b[a[x]] for x in range(83))
    assert all(maps[w][x] == y for x,y,w in edges)
    return True


def squares(tables):
    maps = []
    for w, edges in enumerate(tables):
        maps.append([{x: (y, (x, y, w)) for x, y in edges},
                     {y: (x, (x, y, w)) for x, y in edges}])
    found = {}
    for a, b in itertools.product(*maps):
        for start in a.keys() & b.keys():
            u, e = a[start]
            v, f = b[start]
            if u in b and v in a and b[u][0] != a[v][0]:
                support = tuple(sorted({e, f, b[u][1], a[v][1]}))
                cost = sum(tables[w][x, y] == 1 for x, y, w in support)
                found[support] = (cost, [start, u, b[u][0]], [start, v, a[v][0]])
    return found


def main():
    raw = (ROOT / 'data/corpus.json').read_bytes()
    corpus = json.loads(raw)['full']
    tables = []
    for name in ('H3', 'H5'):
        a, i, b, j, n = WINDOWS[name]
        tables.append(Counter(zip(corpus[a][i:i+n], corpus[b][j:j+n])))
    anchors, singles = [], []
    for w, table in enumerate(tables):
        for (x,y), count in table.items():
            (anchors if count > 1 else singles).append((x,y,w))
    conflicts = squares(tables)
    cost = min(value[0] for value in conflicts.values())
    # A replay for each smaller subset proves a lower bound for arbitrary
    # commuting permutations as well as for the more restrictive circle.
    counts = Counter()
    digest = hashlib.sha256()
    unresolved = []
    for k in range(min(cost, 3)):
        for subset in itertools.combinations(singles, k):
            key = fit(anchors + list(subset), [], [])
            if key is None:
                unresolved.append(subset)
            else:
                counts[k] += 1
                digest.update(bytes(key['cuts'] + key['deck']))
    # Condition on BOTH sets of anchors exactly; independently conjugate H5
    # on the jointly unanchored labels. H3 is kept fixed. These permutations
    # preserve multiplicities and paths within H5, not inter-window context.
    known = {v for x,y,w in anchors for v in (x,y)}
    free = sorted(set(range(83)) - known)
    rng = random.Random(1830)
    controls = Counter()
    for _ in range(999):
        perm = dict(zip(free, rng.sample(free, len(free))))
        renamed = Counter({(perm.get(x,x), perm.get(y,y)): n
                           for (x,y),n in tables[1].items()})
        controls[min((v[0] for v in squares([tables[0],renamed]).values()),
                     default=99)] += 1
    planted = [Counter({(x,(x+d)%83): 1 for x in range(83)}) for d in (1,9)]
    assert not squares(planted)
    orbits = {}
    for k in range(cost):
        missing = [s for s in itertools.combinations(singles,k)
                   if not independent_orbits(anchors + list(s))]
        orbits[k] = {"total": len(list(itertools.combinations(singles,k))),
                     "missing": missing}
    return dict(corpus_sha256=hashlib.sha256(raw).hexdigest(),
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, header-inclusive, half-open',
                certificates=[dict(edges=e, cost=v[0], paths=v[1:]) for e,v in conflicts.items()],
                witnessed_subset_sizes=counts, unresolved=unresolved, disjoint_orbits=orbits,
                witness_stream_sha256=digest.hexdigest(), control_minimum=controls)


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
