"""Exact bounded DFS on partial root permutations, with streaming physical replay."""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def recover(rows, words, fixed, limit, size=83, width=41, distance=33, shift=8):
    positions = fixed.copy()
    free = set(range(size)) - set(positions.values())
    nodes = 0
    stopped = False
    keys = []
    def visit():
        nonlocal nodes, stopped
        if nodes >= limit:
            stopped = True
            return
        nodes += 1
        options = {}
        traces = []
        for row in rows:
            slots = list(range(size))
            heads = []
            traces.append(heads)
            for card in row:
                if card not in positions:
                    allowed = free.intersection(slots[:width])
                    if card in options:
                        allowed.intersection_update(options[card])
                    if not allowed:
                        return
                    options[card] = allowed
                    break
                head = slots.index(positions[card])
                if head >= width:
                    return
                heads.append(head)
                partner = (head + distance) % size
                slots[head], slots[partner] = slots[partner], slots[head]
                slots = slots[-shift:] + slots[:-shift]
        for a, u, b, v, length in words:
            shared = min(length-1, len(traces[a])-u-1, len(traces[b])-v-1)
            if shared > 0 and traces[a][u+1:u+1+shared] != traces[b][v+1:v+1+shared]:
                return
        if not options:
            assert len(positions) == size
            keys.append(sorted(positions, key=positions.get))
            return
        card = min(options, key=lambda c:(len(options[c]), c))
        for slot in sorted(options[card]):
            positions[card] = slot
            free.remove(slot)
            visit()
            free.add(slot)
            del positions[card]
            if stopped:
                return
    visit()
    return dict(nodes=nodes, exhaustive=not stopped, keys=keys)

if __name__ == '__main__':
    import itertools
    # Independent literal deck enumeration on all observations of length three at p=5.
    for row in itertools.product(range(5), repeat=3):
        rows = [row, tuple(range(5))]
        good = []
        for key in itertools.permutations(range(5)):
            for obs in rows:
                deck = list(key)
                for c in obs:
                    h = deck.index(c)
                    if h >= 3:
                        break
                    j = (h+2)%5
                    deck[h], deck[j] = deck[j], deck[h]
                    deck = deck[-1:]+deck[:-1]
                else:
                    continue
                break
            else:
                good.append(key)
        ans = recover(rows, [], {}, 10000, 5,3,2,1)
        assert ans['exhaustive'] and sorted(map(tuple, ans['keys'])) == good
    src = json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text())
    meta = json.loads((ROOT/'experiments/naugam_binary_cnf/control_meta.json').read_text())
    order = list(range(83))
    random.Random(1006).shuffle(order)
    out = {}
    for missing in (4,8,12,16,20,24,32,64):
        fixed = {c:src['key'].index(c) for c in order[missing:]}
        out[missing] = recover(meta['rows'],meta['words'],fixed,5000)
        print(missing,out[missing]['nodes'],out[missing]['exhaustive'],len(out[missing]['keys']),src['key'] in out[missing]['keys'],flush=True)
    (HERE/'direct.json').write_text(json.dumps(out))

