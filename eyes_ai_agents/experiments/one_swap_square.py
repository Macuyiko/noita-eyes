"""Necessary square tests on the W4/E5 pair for roots differing by one label swap."""
from pathlib import Path
from itertools import combinations
import hashlib
import json
import random
from overlap_shared_entry_orbits import conflict

HERE = Path(__file__).resolve().parent


def survives(pairs, swap):
    a, b = swap
    maps = [{}, {}, {}]
    for phase, x, y in pairs:
        x = b if x == a else a if x == b else x
        maps[phase][x] = y
    maps.extend([{y:x for x,y in f.items()} for f in maps])
    for f, g in combinations(maps, 2):
        # Both mixed paths must define one partial bijection, even when
        # only one of the paths is directly observed at a given source.
        forward, backward = {}, {}
        for first, second in ((f, g), (g, f)):
            for x, m in first.items():
                if m in second:
                    y = second[m]
                    if forward.setdefault(x, y) != y or backward.setdefault(y, x) != x:
                        return False
    return True


def orbit_ok(pairs, swap):
    a,b = swap
    edges = []
    for phase,x,y in pairs:
        x = b if x==a else a if x==b else x
        delta = tuple(int(i==phase) for i in range(5))
        edges.append(((0,x),(0,y),delta,None))
    return conflict(edges) is None


def main():
    source = HERE.parent / 'data/corpus.json'
    shapes = HERE / 'triple_branch_gap.json'
    data = json.loads(source.read_bytes())['full']
    assert sum(map(len, data.values())) == 1036
    cases = next(r['solutions'] for r in json.loads(shapes.read_bytes())['results'] if r['w4_omitted'] == 67)
    edits = sorted({i for case in cases for i, panel in case if panel == 2})
    swaps = list(combinations(range(83), 2))
    controls = []
    for seed in range(32):
        rng = random.Random(seed)
        deck = rng.sample(range(83), 83)
        swap = rng.choice(swaps)
        pairs = []
        for phase in range(3):
            offset = rng.randrange(83)
            for x in rng.sample(range(83), 25):
                w = deck[x]
                w = swap[1] if w == swap[0] else swap[0] if w == swap[1] else w
                pairs.append((phase, w, deck[(x+offset)%83]))
        assert survives(pairs, swap) and orbit_ok(pairs, swap)
        controls.append(hashlib.sha256(json.dumps([deck,swap,pairs]).encode()).hexdigest())
    results = {}
    orbit = {}
    for edit in edits:
        pairs = [(int(i>=8)+int(i>edit), data['W4'][59+i+int(i>=8)], data['E5'][58+i])
                 for i in range(45) if i != edit]
        for phase in range(3):
            rows = [(x,y) for p,x,y in pairs if p==phase]
            assert len(dict(rows)) == len(set(rows)) == len({y for x,y in rows})
        assert not survives(pairs, (-1,-1))
        results[edit] = [s for s in swaps if survives(pairs,s)]
        orbit[edit] = [s for s in results[edit] if orbit_ok(pairs,s)]
    print({e:(len(results[e]),len(orbit[e])) for e in edits})
    out = dict(coordinates='zero-based header-inclusive; edit is offset from E5 raw58', cases=len(cases), square_survivors=results, orbit_survivors=orbit,
               synthetic_key_and_trace_hashes=controls, hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,shapes,Path(__file__),HERE/'overlap_shared_entry_orbits.py',HERE/'overlap_commuting_differences.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__ == '__main__':
    main()


