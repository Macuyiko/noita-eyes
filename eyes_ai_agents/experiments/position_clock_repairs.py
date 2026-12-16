"""Minimum false singleton correspondences for the common-reset 83-cycle clock."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import itertools
from pathlib import Path
import random

from anchor_prediction_symmetry import ROOT, WINDOWS


def conflict_or_key(edges):
    graph = defaultdict(list)
    for row in edges:
        x,y,step = row
        graph[x].append((y,step,row))
        graph[y].append((x,-step,row))
    seen = set()
    components = []
    for root in sorted(graph):
        if root in seen:
            continue
        paths = {root: set()}
        positions = {root: 0}
        occupied = {0:root}
        queue = [root]
        for x in queue:
            for y,delta,row in graph[x]:
                slot = (positions[x]+delta)%83
                path = paths[x] | {row}
                if y in positions:
                    if positions[y] != slot:
                        return path | paths[y], None
                elif slot in occupied:
                    return path | paths[occupied[slot]], None
                else:
                    positions[y] = slot
                    occupied[slot] = y
                    paths[y] = path
                    queue.append(y)
        components.append(positions)
        seen.update(positions)
    # A packing failure is UNKNOWN; no exclusion is based on a failed packing.
    rng = random.Random(1831)
    for _ in range(24):
        deck = [None]*83
        for comp in sorted(components,key=len,reverse=True):
            shifts = [s for s in range(83)
                      if all(deck[(p+s)%83] is None for p in comp.values())]
            if not shifts:
                break
            shift = rng.choice(shifts)
            for x,p in comp.items():
                deck[(p+shift)%83] = x
        else:
            spare = iter(sorted(set(range(83))-set(deck)))
            deck = [next(spare) if x is None else x for x in deck]
            assert sorted(deck)==list(range(83))
            assert all(deck[(deck.index(x)+d)%83]==y for x,y,d in edges)
            return None, deck
    return None, None


def solve(anchors,singles, limit=6):
    allrows = anchors | singles
    cache = {}
    for cap in range(limit+1):
        visited = set()
        unknown = False
        def branch(gone):
            nonlocal unknown
            if gone in visited:
                return
            visited.add(gone)
            if gone not in cache:
                cache[gone] = conflict_or_key(sorted(allrows-gone))
            conflict, deck = cache[gone]
            if deck:
                return sorted(gone),deck
            if conflict is None:
                unknown = True
            elif len(gone)<cap:
                for row in sorted(conflict & singles):
                    result = branch(gone | {row})
                    if result:
                        return result
        result = branch(frozenset())
        if result:
            return dict(minimum=cap,removed=result[0],deck=result[1],
                        deck_sha256=sha256(bytes(result[1])).hexdigest())
        if unknown:
            return dict(minimum='UNKNOWN', lower=cap)
    return dict(minimum='>6')


def alphabet_bound(edges, data, combine=False):
    # In a connected component chart positions are known up to one shift.
    # That shift renames decoded slots without changing their distinct count.
    graph = defaultdict(list)
    for x,y,d in edges:
        graph[x].append((y,d))
        graph[y].append((x,-d))
    unseen = set(range(83))
    bound = 0
    supports = []
    while unseen:
        root = min(unseen)
        q = {root:0}
        queue = [root]
        for x in queue:
            for y,d in graph[x]:
                slot = (q[x]+d)%83
                if y in q:
                    if q[y]!=slot:
                        return None
                else:
                    q[y]=slot
                    queue.append(y)
        if len(set(q.values()))!=len(q):
            return None
        unseen.difference_update(q)
        slots = {(q[c]-t)%83 for panel in data.values()
                 for t,c in enumerate(panel) if t and c in q}
        bound = max(bound,len(slots))
        supports.append(sum(1<<p for p in slots))
    if combine:
        largest = sorted(supports,key=int.bit_count,reverse=True)
        mask = (1<<83)-1
        rings = [sorted({((m<<s)|(m>>(83-s))) & mask for s in range(83)})
                 for m in largest[1:]]
        first_four = min((largest[0]|a|b|c).bit_count()
                         for a,b,c in itertools.product(*rings[:3]))
        visits = 0
        def threshold(used, i):
            nonlocal visits
            visits += 1
            if visits > 2000000:
                raise TimeoutError
            if i==len(rings):
                return True
            return any(threshold(used|r,i+1) for r in rings[i]
                       if (used|r).bit_count()<=60)
        try:
            sixty = threshold(largest[0],0) if largest[0].bit_count()<=60 else False
        except TimeoutError:
            sixty = 'UNKNOWN'
        sizes = []
        if sixty is False:
            # Independent breadth-first check using sets of residues.
            groups = [{i for i in range(83) if m & (1<<i)} for m in largest]
            frontier = {frozenset(groups[0])}
            for group in groups[1:]:
                translated = [{(p+s)%83 for p in group} for s in range(83)]
                frontier = {u | v for u in frontier for v in translated if len(u | v)<=60}
                sizes.append(len(frontier))
                if not frontier:
                    break
            assert not frontier
        return dict(first_four=first_four,relaxed_fits_60=sixty,visits=visits,
                    frontier_after_each_addition=sizes)
    return bound


def run():
    raw = (ROOT/'data/corpus.json').read_bytes()
    data = json.loads(raw)['full']
    tables = []
    for name in ('H3','H5'):
        a,i,b,j,n = WINDOWS[name]
        tables.append(Counter((x,y,j-i) for x,y in zip(data[a][i:i+n],data[b][j:j+n])))
    anchors = {row for t in tables for row,k in t.items() if k>1}
    singles = {row for t in tables for row,k in t.items() if k==1}
    planted = {(x,(x+3)%83,3) for x in range(83)}
    assert solve(planted,{(7,12,5)})['minimum']==0
    assert solve(planted,{(7,13,5)})['minimum']==1
    target = solve(anchors,singles)
    planted_text = {'p': [((t+t%7)%83) for t in range(137)]}
    assert alphabet_bound(planted,planted_text)==7
    assert alphabet_bound(set(),planted_text,True)['relaxed_fits_60'] is True
    repair_bounds = Counter()
    for deleted in itertools.combinations(sorted(singles),target['minimum']):
        bounds = alphabet_bound((anchors|singles)-set(deleted),data)
        if bounds is not None:
            repair_bounds[bounds] += 1
    known = {v for x,y,d in anchors for v in (x,y)}
    free = sorted(set(range(83))-known)
    rng = random.Random(1831)
    controls = Counter()
    for _ in range(99):
        ren = dict(zip(free,rng.sample(free,len(free))))
        control = {(ren.get(x,x),ren.get(y,y),d) if d==5 else (x,y,d) for x,y,d in singles}
        controls[str(solve(anchors,control)['minimum'])] += 1
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='zero-based, header-inclusive, half-open', target=target,
                controls=controls, body_alphabet_bound_anchors=alphabet_bound(anchors,data),
                four_component_anchor_bound=alphabet_bound(anchors,data,True),
                body_alphabet_bounds_minimum_repairs=repair_bounds)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
