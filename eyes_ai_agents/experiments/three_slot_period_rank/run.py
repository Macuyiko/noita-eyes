"""Bound partition rank on a repeated input block using endpoint return constraints."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def obligations(trace, period):
    last = {}
    seen = set()
    for end, c in enumerate(trace):
        if c in last:
            start = last[c]
            edges = {tuple(sorted((outer % period, inner % period)))
                     for outer in (start, end) for inner in range(start+1, end)}
            if all(a != b for a,b in edges):
                seen.add(tuple(sorted(edges)))
        last[c] = end
    return sorted(seen,key=lambda x:(len(x),x))


def cover(sets):
    # Exact minimum transversal. Include one member of the smallest uncovered set.
    if not sets:
        return ()
    chosen = min(sets,key=lambda bits:(bits.bit_count(),bits))
    best = None
    while chosen:
        bit = chosen & -chosen
        chosen ^= bit
        rest = tuple(x for x in sets if not x & bit)
        if best is not None and rest and len(best)<=2:
            continue
        answer = (bit.bit_length()-1,) + cover(rest)
        if best is None or len(answer)<len(best):
            best = answer
    return best


def bound(ob, order):
    rank = {v:i for i,v in enumerate(order)}
    masks = set()
    for edges in ob:
        mask = 0
        for a,b in edges:
            mask |= 1 << max(rank[a],rank[b])
        masks.add(mask)
    minimal = []
    for mask in sorted(masks,key=lambda x:(x.bit_count(),x)):
        if not any(s & mask == s for s in minimal):
            minimal.append(mask)
    hit = cover(tuple(minimal))
    return hit, minimal


def replay(chart, word):
    deck = list(range(2*len(chart)+1))
    result = []
    for u in word:
        h,t,z=2*u+1,2*u+2,chart[u]
        result.append(deck[h])
        deck[t],deck[z],deck[h]=deck[h],deck[t],deck[z]
    return result


def main():
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    x=data['E2'][41:106]
    ob=obligations(x,35)
    origins=list(range(35))
    rng=random.Random(997)
    best=None
    for turn in range(256):
        order=origins.copy()
        if turn: rng.shuffle(order)
        hit,masks=bound(ob,order)
        if best is None or len(hit)>len(best['hit']):
            best=dict(order=order,hit=hit,masks=masks)
    rng=random.Random(997)
    for _ in range(400):
        k=rng.randrange(2,8)
        chart=[rng.randrange(2*u+1) for u in range(k)]
        word=[rng.randrange(k) for _ in range(7)]
        trace=replay(chart,word+word[:5])
        order=rng.sample(range(7),7)
        hit,masks=bound(obligations(trace,7),order)
        real={i for i,u in enumerate(order) if word[u] in [word[v] for v in order[:i]]}
        assert all(any(mask >> i & 1 for i in real) for mask in masks)
        brute=next(n for n in range(8) if any(all(any(mask >> i & 1 for i in c) for mask in masks)
             for c in itertools.combinations(range(7),n)))
        assert len(hit)==brute<=7-len(set(word))
    def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(corpus_sha256=sha(path),code_sha256=sha(Path(__file__)),
                coords='E2 raw[41:106), period 35, equal raw[41:71) and [76:106)',
                obligations=len(ob),controls=400,orders=256,certificate=best)
    (HERE/'result.json').write_text(json.dumps(result,indent=2))
    print(len(ob),len(best['hit']),len(best['masks']))
if __name__=='__main__':
    main()
