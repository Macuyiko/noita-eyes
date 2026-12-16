"""Necessary head domains for one rotation and one optional fixed transposition."""
import hashlib
import json
import random
from pathlib import Path

import z3
from class_source_paths import inspect

ROOT = Path(__file__).resolve().parents[1]


def routes(size, distance, length):
    full = (1 << size) - 1
    ends = 1 | (1 << distance)
    layers = [[1 << i for i in range(size)]]
    for _ in range(length):
        layer = []
        for mask in layers[-1]:
            if mask & ends:
                mask |= ends
            layer.append(((mask << 1) & full) | (mask >> (size - 1)))
        layers.append(layer)
    return layers


def prune(text, ct, layers):
    size = len(layers[0])
    domains = {c: (1 << size) - 1 for c in text}
    pairs = [(text[i], text[j], layers[j-i]) for j in range(len(ct))
             for i in range(j) if ct[i] == ct[j]]
    changed = True
    while changed:
        changed = False
        for a, b, reach in pairs:
            src, dst = 0, 0
            for i, reachable in enumerate(reach):
                bit = 1 << i
                if domains[a] & bit:
                    targets = reachable & domains[b]
                    targets &= bit if a == b else ~bit
                    if targets:
                        src |= bit
                        dst |= targets
            if not src:
                return False
            if src != domains[a] or dst != domains[b]:
                domains[a], domains[b] = src, dst
                changed = True
    return True


def classes(text, ct):
    candidates = {c: {a: int(a == c) for a in text} for c in sorted(set(text))}
    for name, rule in [('one row', lambda a: 0), ('vowels', lambda a: a.lower() in 'aeiou'),
                       ('punctuation', lambda a: not a.isalpha()),
                       ('case and punctuation', lambda a: (a.isupper(), a.isalpha()))]:
        candidates[name] = {a: rule(a) for a in text}
    return [k for k, v in candidates.items()
            if inspect({'E1': ct}, {'E1': text}, v)['reason'] == 'no obstruction']


def joint(text, ct, layers, distance):
    size = len(layers[0])
    heads = {c:z3.Int(f'h{n}') for n,c in enumerate(sorted(set(text)))}
    solver = z3.Solver()
    solver.set(timeout=15000)
    solver.add(z3.Distinct(*heads.values()))
    for head in heads.values():
        solver.add(head >= 0, head < size)
    for j in range(len(ct)):
        for i in range(j):
            if ct[i] != ct[j]:
                continue
            choices = []
            for a, mask in enumerate(layers[j-i]):
                ends = [heads[text[j]] == b for b in range(size) if mask >> b & 1]
                choices.append(z3.And(heads[text[i]] == a, z3.Or(*ends)))
            solver.add(z3.Or(*choices))
    necessary = solver.check()
    if necessary != z3.sat:
        return dict(heads=str(necessary))
    # Track the original slots in a frame rotating with the deck.
    deck = list(range(size))
    origins = {v:z3.Int(f's{v}') for v in set(ct)}
    solver.add(z3.Distinct(*origins.values()))
    switches = []
    for i,(c, label) in enumerate(zip(text,ct)):
        for h in range(size):
            solver.add(z3.Implies(heads[c] == h, deck[(h-i) % size] == origins[label]))
        x,y = (-i) % size, (distance-i) % size
        swap = z3.Bool(f'w{i}')
        switches.append(swap)
        a,b = deck[x],deck[y]
        left,right = z3.Ints(f'l{i} r{i}')
        solver.add(left == z3.If(swap,b,a), right == z3.If(swap,a,b))
        deck[x],deck[y] = left,right
    physical = solver.check()
    if physical == z3.sat:
        m = solver.model()
        initial = [None]*size
        for label,slot in origins.items():
            initial[m.eval(slot).as_long()] = label
        for i,c in enumerate(text):
            assert initial[m.eval(heads[c]).as_long()] == ct[i]
            if z3.is_true(m.eval(switches[i])):
                initial[0],initial[distance] = initial[distance],initial[0]
            initial = initial[-1:] + initial[:-1]
    return dict(heads='sat', physical=str(physical))


def run():
    corpus = ROOT / 'data/corpus.json'
    rivals = Path(__file__).with_name('waite_source_repeat.json')
    data = json.loads(corpus.read_bytes())['full']
    assert sum(map(len, data.values())) == 1036
    target = data['E1'][32:99]
    texts = json.loads(rivals.read_text(encoding='utf-8-sig'))['sources'][0]['hits']
    rng = random.Random(1413)
    reports = []
    for ct in (target, target[1:] + target[:1]):
        reports.append([dict(text=t, free_rows_pass=classes(t, ct), distances=[]) for t in texts])
    for distance in range(1, 42):
        layers = routes(83, distance, 66)
        text = rng.choices(range(20), k=67)
        deck = rng.sample(range(83), 83)
        ct = []
        for h in text:
            ct.append(deck[h])
            if h % 2:
                deck[0], deck[distance] = deck[distance], deck[0]
            deck = deck[-1:] + deck[:-1]
        assert prune(text, ct, layers)
        assert inspect({'p': ct}, {'p': text}, {h:h%2 for h in text})['reason'] == 'no obstruction'
        if distance in (1,7):
            assert joint(text[:9],ct[:9],layers,distance).get('physical') == 'sat'
        for rows, ct in zip(reports, (target, target[1:] + target[:1])):
            for row in rows:
                if prune(row['text'], ct, layers):
                    row['distances'].append(distance)
                    row.setdefault('joint', {})[distance] = joint(row['text'],ct,layers,distance)
    files = [corpus, rivals, Path(__file__), Path(__file__).with_name('class_source_paths.py')]
    return dict(coordinates='E1 raw[32:99), retrospective', plants=41, target=reports[0],
                rotation_control=reports[1], hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})


if __name__ == '__main__':
    result = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2))
    for r in result['target']:
        print(r['text'][:10], r['distances'])
