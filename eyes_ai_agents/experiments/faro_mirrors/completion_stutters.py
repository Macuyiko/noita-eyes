"""Sensitivity of N1379 reserve predictions to its unfitted deck labels."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
from joint_key import ROOT, decode


def run():
    corpus = ROOT/'data/corpus.json'
    source = Path(__file__).with_name('joint_key.json')
    key = json.loads(source.read_text())['witness']
    panels = json.loads(corpus.read_text())['full']
    fitted = [panels['E1'][1:50], panels['W1'][1:50], panels['E2'][1:29]]
    reserve = [panels[name][1:43] for name in ('E4','E5')]
    deck = key['initial']
    opts = key['d'],key['pivot'],set(key['special'])
    expected = [decode(row,deck,*opts) for row in fitted]
    pinned = set().union(*fitted)
    free = [i for i,c in enumerate(deck) if c not in pinned]
    changed = {i for i,(a,b) in enumerate(zip(*reserve),1) if a != b}
    possible = {c:{deck.index(c)} if c in pinned else set(free) for c in deck}
    forced = []
    for t,(a,b) in enumerate(zip(*reserve),1):
        if possible[a].isdisjoint(possible[b]):
            forced.append(t)
        possible = {c:{(y-1)%83 for x in heads for y in
                       ((0,2) if x in (0,2) else (x,))}
                    for c,heads in possible.items()}
    assert opts[:2] == (2,False)
    def measure(candidate):
        assert all(decode(row,candidate,*opts) == h for row,h in zip(fitted,expected))
        left,right = (decode(row,candidate,*opts) for row in reserve)
        edits = {i for i,(a,b) in enumerate(zip(left,right),1) if a != b}
        return tuple(sorted(changed-edits)),tuple(sorted(edits-changed))
    def tally(candidates):
        counts = Counter(measure(c) for c in candidates)
        return [dict(explained=a,extra=b,count=n) for (a,b),n in counts.most_common()]
    def swaps():
        for i,j in combinations(free,2):
            c = deck.copy()
            c[i],c[j] = c[j],c[i]
            yield c
    def shuffled():
        rng = random.Random(1381)
        for _ in range(2000):
            c = deck.copy()
            for i,j in zip(free,rng.sample(free,len(free))):
                c[i] = deck[j]
            yield c
    return dict(coordinates='raw zero-based header-inclusive half-open; E4/E5 [1:43), previously exposed',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        [corpus,source,Path(__file__),source.with_suffix('.py')]},
                free=len(free), literal_differences=sorted(changed),forced=forced,baseline=measure(deck),
                swaps=tally(swaps()),reshuffles=tally(shuffled()))


if __name__=='__main__':
    report = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    for mode in ('swaps','reshuffles'):
        print(mode,report['free'],report['baseline'],report[mode][:6])
