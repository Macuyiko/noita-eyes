"""Necessary individual-card reachability for the N1926 simulation layout."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

here = Path(__file__).resolve().parent
source = here.parent / 'data/corpus.json'
full = json.loads(source.read_bytes())['full']
heads = list(range(1,74,2))
read = sum(1 << h for h in heads)
all_slots = (1 << 83)-1


def possible(rows, pair):
    a,b = pair
    flip = (1 << a) | (1 << b)
    for label in sorted(set().union(*map(set,rows)),key=lambda c:-sum(row.count(c) for row in rows)):
        root = all_slots
        for row in rows:
            mask = all_slots
            for c in reversed(row):
                mask = (mask >> 1) | ((mask & 1) << 82)
                if mask & flip:
                    mask |= flip
                if c == label:
                    mask &= read
                if not mask:
                    return False
            root &= mask
            if not root:
                return False
    return True


def plant(pair):
    rng = Random(192601)
    origin = list(range(83))
    rng.shuffle(origin)
    rows = []
    for name in full:
        deck = origin.copy()
        ct = []
        for _ in full[name]:
            h = rng.choice(heads)
            ct.append(deck[h])
            if h % 4 == 1:
                a,b = pair
                deck[a],deck[b] = deck[b],deck[a]
            deck = deck[-1:] + deck[:-1]
        rows.append(ct)
    assert possible(rows,pair)


plant((3,49))
results = {}
for start in (0,1):
    rows = [s[start:] for s in full.values()]
    results[start] = [p for p in combinations(heads,2) if possible(rows,p)]
print(json.dumps(dict(survivors=results, corpus=sha256(source.read_bytes()).hexdigest(),
    script=sha256(Path(__file__).read_bytes()).hexdigest(),plant_seed=192601,plant_pair=[3,49])))
