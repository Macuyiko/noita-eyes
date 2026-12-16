"""Necessary orbit constraints for a common ordinary update between isolated edits."""
import hashlib
import itertools
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ANCHORS = [('W1', 50), ('W1', 80), ('E2', 55), ('E2', 90)]
ROOT = Path(__file__).resolve().parents[1]


def layout(k):
    panels = defaultdict(dict)
    for i, (name, a) in enumerate(ANCHORS):
        for z in range(-18, 16):
            # W1's physical overlap identifies columns 12..15 with -18..-15.
            head = (z - 30 if z >= 12 else z) if z != k else 100 + i
            assert panels[name].setdefault(a + z, head) == head
    panels['E2'][71] = 200
    return panels


def project(rows, k, gap_reset, construct=False):
    graph = defaultdict(list)
    unequal = []
    for name, cells in layout(k).items():
        segment = []
        for t, h in sorted(cells.items()):
            c = rows[name][t]
            for u, g, d in segment:
                # A**u(head[g]) = A**t(head[h]) iff emissions match.
                if c == d:
                    graph[g].append((h, u-t))
                    graph[h].append((g, t-u))
                else:
                    unequal.append((g, h, u-t))
            segment.append((t, h, c))
            if h in range(100,104) or (gap_reset and h == 200):
                segment = []
    # Each exceptional letter needs its own head. Ordinary letters may coincide.
    unequal.extend((a,b,0) for a,b in itertools.combinations(range(100,104),2))
    potentials = {}
    report = []
    for v in list(graph):
        if v in potentials:
            continue
        component = {v:0}
        stack = [v]
        period = 0
        while stack:
            g = stack.pop()
            for h,delta in graph[g]:
                value = component[g]+delta
                if h in component:
                    period = math.gcd(period,value-component[h])
                else:
                    component[h] = value
                    stack.append(h)
        potentials.update(component)
        bad = {component[g]+d-component[h] for g,h,d in unequal if g in component and h in component}
        lengths = [m for m in range(1,84) if period%m == 0 and all(x%m for x in bad)]
        report.append(dict(heads=sorted(component),period=period,lengths=lengths,offsets=component))
    if construct:
        if not all(83 in c['lengths'] for c in report):
            return None
        components = [c['offsets'] for c in report]
        all_heads = set().union(*(set(d.values()) for d in layout(k).values()))
        components.extend({h:0} for h in sorted(all_heads-potentials.keys()))
        components.sort(key=len,reverse=True)
        for marker in range(100,104):
            unequal.extend((marker,h,0) for h in all_heads-{marker})
        rng = random.Random(37)
        for attempt in range(128):
            assigned = {}
            for comp in components:
                choices = list(range(83))
                rng.shuffle(choices)
                for shift in choices:
                    trial = assigned | {h:(shift+d)%83 for h,d in comp.items()}
                    if all((trial[g]+d-trial[h])%83 for g,h,d in unequal if g in trial and h in trial):
                        assigned = trial
                        break
                else:
                    break
            else:
                return replay(rows,k,assigned,attempt)
        return None
    return report


def replay(rows,k,assigned,attempt):
    roots = {}
    moves = {}
    ordinary = list(range(1,83))+[0]
    for name,cells in layout(k).items():
        segments = [[]]
        for t,h in sorted(cells.items()):
            segments[-1].append((t,h))
            if 100 <= h < 104:
                segments.append([])
        previous = None
        for segment in segments:
            slots = {(assigned[h]+j)%83:rows[name][t] for j,(t,h) in enumerate(segment)}
            spare = iter(sorted(set(range(83))-set(slots.values())))
            deck = [slots[j] if j in slots else next(spare) for j in range(83)]
            assert len(set(deck))==83
            if previous is None:
                roots[name]=deck
            else:
                moves[marker]=[previous.index(c) for c in deck]
            for t,h in segment:
                assert deck[assigned[h]]==rows[name][t]
                if 100 <= h < 104:
                    previous=deck
                    marker=assigned[h]
                else:
                    deck=deck[1:]+deck[:1]
    for name,cells in layout(k).items():
        deck=roots[name]
        for t,h in sorted(cells.items()):
            assert deck[assigned[h]]==rows[name][t]
            deck=[deck[j] for j in moves.get(assigned[h],ordinary)]
    key=dict(roots=roots,moves=moves,heads=assigned,ordinary=ordinary)
    return dict(key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest(),used_heads=len(set(assigned.values())),attempt=attempt)


def plant(seed,k):
    rng = random.Random(seed)
    perm = list(range(83))
    rng.shuffle(perm)
    ordinary = [perm[(perm.index(i)+1)%83] for i in range(83)] if seed%2 else perm
    moves = {h:rng.sample(range(83),83) for h in range(100,104)}
    heads = dict(zip(sorted(set().union(*(set(d.values()) for d in layout(k).values()))),rng.sample(range(83),40)))
    rows = {}
    for name,cells in layout(k).items():
        deck = rng.sample(range(83),83)
        rows[name] = [None]*(max(cells)+1)
        for t,h in sorted(cells.items()):
            rows[name][t] = deck[heads[h]]
            deck = [deck[j] for j in moves.get(h,ordinary)]
    return rows


if __name__ == '__main__':
    source = ROOT/'data/corpus.json'
    rows = json.loads(source.read_bytes())['full']
    results = {}
    for k in range(4,8):
        for gap in (False,True):
            results[f'{k}/{gap}'] = project(rows,k,gap)
        for seed in range(16):
            for gap in (False,True):
                components = project(plant(seed,k),k,gap)
                assert all(c['lengths'] for c in components)
                if seed%2:
                    assert all(83 in c['lengths'] for c in components)
    fits={k:project(rows,k,False,True) for k in range(4,8)}
    print({k:v and v["used_heads"] for k,v in fits.items()})
    out = dict(fits=fits,results=results,controls='64 planted independent-root trajectories, both gap settings; odd seeds single 83-cycle',coordinates='raw, header inclusive; W1 50/80 E2 55/90 offsets [-18,16)',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    for model,cs in results.items():
        print(model,[(len(c['heads']),c['period'],len(c['lengths']),83 in c['lengths']) for c in cs if not c['lengths'] or 83 not in c['lengths']])
