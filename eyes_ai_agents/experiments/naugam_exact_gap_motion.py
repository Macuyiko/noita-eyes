"""Attainable passive counts for one observed return with arbitrary entry and heads.

Work in the rotating frame with D normalized to one. The marked card is never
read inside the gap. Immediately after mover x passes it, x is one ahead.
For the first duplicated mover to pass it again, x must reach one behind by
gaining n-2 more positions. A reverse crossing would require reading the
marked card. Before this second crossing x has at most f-2 other reads and
the marked card at most u-1 other passive displacements (all distinct by
first duplication). Here f is maximum interior frequency and u its distinct
count. Thus u+f <= n-1 suffices to rule out a duplicated mover.

The explicit layouts below independently realize every remaining count. Every
post-read circle is attainable by undoing the marked card's initial swap.
"""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def hits(after, interior, marked):
    deck = list(after)
    count = 0
    for label in interior:
        i = deck.index(label)
        j = (i+1)%len(deck)
        count += deck[j] == marked
        deck[i],deck[j] = deck[j],deck[i]
    return count


def witness(n, marked, interior, k):
    ordered = list(dict.fromkeys(interior))
    unused = sorted(set(range(n))-{marked}-set(ordered))
    # First k distinct movers encounter the marked card in first-occurrence order.
    # All unused cards sit between the remaining movers and the selected chain.
    after = [marked]+ordered[k:]+unused+ordered[:k][::-1]
    assert hits(after,interior,marked)==k


def checks():
    for n in (4,5):
        marked = 0
        for size in range(5):
            for interior in product(range(1,n),repeat=size):
                counts = Counter(interior)
                u = len(counts)
                if u+max(counts.values(),default=0)>n-1:
                    continue
                oracle = {hits((0,)+tail,interior,0) for tail in permutations(range(1,n))}
                assert oracle == set(range(u+1))
                for k in oracle:
                    witness(n,marked,interior,k)


if __name__ == '__main__':
    checks()
    src = root/'data/corpus.json'
    rows = json.loads(src.read_bytes())['full']
    bounds = []
    for name,row in rows.items():
        last = {}
        for j,c in enumerate(row):
            if c in last:
                i = last[c]
                interior = row[i+1:j]
                cnt = Counter(interior)
                u = len(cnt)
                assert u+max(cnt.values(),default=0)<=82
                for k in range(u+1):
                    witness(83,c,interior,k)
                bounds.append((name,i,j,u))
            last[c] = j
    rates = {}
    for r in range(1,83):
        old = sum((1+(j-i)*r)%83<j-i for name,i,j,u in bounds)
        new = sum((1+(j-i)*r)%83<=u for name,i,j,u in bounds)
        rates[r] = [old,new]
    tightened = sum(j-i-1>u for _,i,j,u in bounds)
    print(len(bounds),tightened,sum(a-b for a,b in rates.values()),max(rates.values(),key=lambda x:x[1]))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=bounds,rates=rates,
        coordinates='All consecutive sightings in nine full raw0 panels; [i,j] gives both endpoints. No fit or holdout.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))}),indent=1))
