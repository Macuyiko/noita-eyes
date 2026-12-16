"""N689: small executable construction, no external dependencies."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def step(deck, selector, orientation=0):
    n = len(deck)
    side = n - 1
    if selector >= side * side:
        if selector not in (side * side, side * side + 1):
            raise ValueError('selector')
        return n * n + selector - side * side
    i, j = 1 + selector // side, 1 + selector % side
    a, b, g = deck[i], deck[j], deck[0]
    output = n * a + b
    if i == j:
        deck[0], deck[i] = a, g
    elif orientation == 0:
        deck[0], deck[j], deck[i] = b, a, g
    else:
        deck[0], deck[i], deck[j] = a, b, g
    return output


def encrypt(inputs, initial, orientation=0):
    deck = list(initial)
    return [step(deck, x, orientation) for x in inputs], deck


def decrypt(outputs, initial, orientation=0):
    deck, inputs = list(initial), []
    n, side = len(deck), len(deck) - 1
    for output in outputs:
        if output >= n * n:
            selector = side * side + output - n * n
        else:
            a, b = divmod(output, n)
            i, j = deck.index(a), deck.index(b)
            if not i or not j:
                raise ValueError('output uses unread pivot')
            selector = (i - 1) * side + j - 1
        if step(deck, selector, orientation) != output:
            raise ValueError('invalid output')
        inputs.append(selector)
    return inputs, deck


def reverse_step(deck, selector, orientation):
    n, side = len(deck), len(deck) - 1
    if selector >= side * side:
        return
    i, j = 1 + selector // side, 1 + selector % side
    if i == j:
        deck[0], deck[i] = deck[i], deck[0]
    elif orientation == 0:
        deck[0], deck[i], deck[j] = deck[i], deck[j], deck[0]
    else:
        deck[0], deck[i], deck[j] = deck[j], deck[0], deck[i]


def screen(rows):
    """rows contain (panel, raw-position, first, second) adjacent records."""
    failures, survivors = [], []
    for a in range(1, 83):
        for b in range(83):
            slots = [(a * t + b) % 83 for t in range(83)]
            for held in (0, 1):  # 0: column, 1: row
                bad = None
                for name, pos, x, y in rows:
                    sx, sy = slots[x], slots[y]
                    if sx >= 81 or sy >= 81:
                        continue
                    cx, cy = (sx % 9, sy % 9) if held == 0 else (sx // 9, sy // 9)
                    if cx == cy:
                        bad = [name, pos, x, y, sx, sy, cx]
                        break
                if bad is None:
                    survivors.append([a, b, held])
                else:
                    failures.append([a, b, held, bad])
    return {'survivors': survivors, 'failures': failures}


def adjacent(panels, offset):
    return [(name, p + offset, row[p], row[p + 1])
            for name, row in panels.items() for p in range(len(row) - 1)]


def plant(seed, sizes):
    rng = random.Random(seed)
    initial, bridge = list(range(9)), list(range(9))
    rng.shuffle(initial)
    rng.shuffle(bridge)
    a, b, orientation = rng.randrange(1, 83), rng.randrange(83), rng.randrange(2)
    inverse = pow(a, -1, 83)
    panels, words = {}, {}
    for name, length in sizes.items():
        word = [rng.randrange(66) for _ in range(length)]
        out, _ = encrypt(word, initial, orientation)
        slots = [9 * (s // 9) + bridge[s % 9] if s < 81 else s for s in out]
        panels[name] = [inverse * (s - b) % 83 for s in slots]
        words[name] = word
    return {'seed': seed, 'initial': initial, 'bridge': bridge, 'decode_a': a,
            'decode_b': b, 'orientation': orientation, 'panels': panels, 'words': words}


def tiny():
    states = list(itertools.permutations(range(4)))
    transitions = pairs = equivariance = 0
    for ori in (0, 1):
        for initial in states:
            for x in range(11):
                out, final = encrypt([x], initial, ori)
                assert decrypt(out, initial, ori) == ([x], final)
                restored = final[:]
                reverse_step(restored, x, ori)
                assert restored == list(initial)
                transitions += 1
                for y in range(11):
                    output, _ = encrypt([x, y], initial, ori)
                    if x < 9 and y < 9:
                        held = output[0] % 4 if ori == 0 else output[0] // 4
                        assert held not in divmod(output[1], 4)
                    pairs += 1
            for other in states:
                rename = dict(zip(initial, other))
                for x in range(11):
                    s = encrypt([x], initial, ori)[0][0]
                    t = encrypt([x], other, ori)[0][0]
                    assert t == (4 * rename[s // 4] + rename[s % 4] if s < 16 else s)
                    equivariance += 1
    return dict(transitions=transitions, pairs=pairs, equivariance=equivariance)


def main():
    started = time.monotonic()
    corpus = json.loads((ROOT / 'data/corpus.json').read_text())
    full = corpus['full']
    assert sum(map(len, full.values())) == 1036
    bodies = {name: row[1:] for name, row in full.items()}
    sources = [plant(seed, {n: len(r) for n, r in bodies.items()})
               for seed in range(689000, 689016)]
    (HERE / 'sources.json').write_text(json.dumps(sources, indent=2) + '\n')
    calibration = tiny()
    controls = []
    for source in sources:
        fit = screen(adjacent(source['panels'], 1))
        key = [source['decode_a'], source['decode_b'], source['orientation']]
        assert key in fit['survivors']
        controls.append({'seed': source['seed'], 'true_key': key,
                         'survivors': fit['survivors'], 'rejected': len(fit['failures'])})
    negative = screen(adjacent({'negative': [0, 0, 1, 1, 2, 2]}, 0))
    assert not negative['survivors']
    actual = screen(adjacent(bodies, 1))
    result = {'seconds': time.monotonic() - started, 'tiny': calibration,
              'actual_pairs': len(adjacent(bodies, 1)), 'actual': actual,
              'controls': controls, 'negative_rejected': len(negative['failures']),
              'hashes': {str(p.relative_to(ROOT)).replace('\\', '/'):
                         hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (ROOT / 'data/corpus.json', HERE / 'PLAN.md',
                                   HERE / 'run.py', HERE / 'sources.json')}}
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('actual', 'controls', 'hashes')}))
    print('actual survivors', actual['survivors'])
    print('control survivor counts', [len(x['survivors']) for x in controls])


if __name__ == '__main__':
    main()
