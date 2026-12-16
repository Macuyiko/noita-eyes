"""Extend the N1387 guarded progression test to every swap separation."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import random
from pathlib import Path
from stride_heads import ROOT, layouts, plants, tester, tree_check

corpus = ROOT / 'data/corpus.json'
here = Path(__file__).parent


def scan(d):
    full = json.loads(corpus.read_bytes())['full']
    # Full-size positive at this separation. Choose a large guardable layout,
    # and force the alternate row when the ordinary landing would be readable.
    stride,origin,_,active = max(layouts(83,d), key=lambda spec:len(spec[3]))
    rng = random.Random(192800+d)
    deck = rng.sample(range(83),83)
    swapped = set()
    for h in sorted(active):
        alt = d if h == 0 else 0 if h == d else h
        if (h-1)%83 in active or ((alt-1)%83 not in active and rng.randrange(2)):
            swapped.add(h)
    planted = []
    for raw in full.values():
        state = deck.copy()
        ct = []
        for _ in raw:
            h = rng.choice(sorted(active))
            ct.append(state[h])
            if h in swapped:
                state[0],state[d] = state[d],state[0]
            state = state[1:]+state[:1]
        assert all(a!=b for a,b in zip(ct,ct[1:]))
        planted.append(ct)
    assert tester(planted,83,d)(sum(1<<h for h in active)) == 'survives'
    key_hash = sha256(bytes([d,stride,origin,len(active)]+deck+sorted(swapped))).hexdigest()
    outcomes = []
    for start in (0,1):
        rows = [r[start:] for r in full.values()]
        check = tester(rows,83,d)
        counts = Counter()
        survivors = []
        for stride,origin,order,heads in layouts(83,d):
            mask = sum(1 << x for x in heads)
            outcome = check(mask)
            if outcome == 'survives':
                if tree_check(rows,83,d,mask) is None:
                    survivors.append([stride,origin,len(heads)])
                else:
                    outcome = 'tree'
            counts[outcome] += 1
        assert sum(counts.values()) == 3403
        if d == 2:
            assert counts == {'empty':3403}
        outcomes.append(dict(counts=counts,survivors=survivors,plant_key_sha256=key_hash,
                             plant_input_sha256=sha256(bytes(x for row in planted for x in row)).hexdigest()))
    return d,outcomes


if __name__ == '__main__':
    plants()
    with ProcessPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(scan,range(1,42)))
    inputs = [corpus,Path(__file__),*[here/p for p in
        ('stride_heads.py','guarded_wheel.py','block_width.py','block_tree.py')]]
    out = dict(results=results,coords='previously exposed, common reset at raw0/raw1 respectively',
               hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in inputs})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    for index in (0,1):
        total = Counter()
        for entries in results.values():
            total.update(entries[index]['counts'])
        print(index,total,flush=True)
