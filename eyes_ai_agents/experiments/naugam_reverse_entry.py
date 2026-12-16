"""Reverse-time conjugacy and unread-label order at displayed panel endings."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random

from unread_order_anchors import CORES, accepts, extract

HERE = Path(__file__).resolve().parent

def encode(deck, word, d, s):
    deck = deck[:]
    ct = []
    for h in word:
        j = (h + d) % len(deck)
        ct.append(deck[h])
        deck[h], deck[j] = deck[j], deck[h]
        deck = deck[-s:] + deck[:-s]
    return ct, deck

def mirror(deck, k, d, s):
    return [deck[(k-1+d+s-j) % len(deck)] for j in range(len(deck))]

def disjoint_pairs(pairs):
    for size in range(len(pairs), 0, -1):
        for sub in itertools.combinations(pairs, size):
            if len({v for pair in sub for v in pair}) == 2*size:
                return sub
    return ()

def main():
    source = HERE.parent / 'data/corpus.json'
    rows = json.loads(source.read_bytes())['full']
    output = {}
    for name, a, i, b, j, n in CORES:
        def flip(row, start):
            return [-1]+row[:0:-1], len(row)+1-start-n
        ar, ai = flip(rows[a], i)
        br, bi = flip(rows[b], j)
        g = extract(ar, ai, br, bi, n)
        assert set(g) == {(x,y) for x,y in zip(rows[a][i:i+n],rows[b][j:j+n])
                          if x not in rows[a][i+n:] and y not in rows[b][j+n:]}
        sub = disjoint_pairs(g)
        output[name] = dict(pairs=g, independent_sides=sub,
            denominator=math.factorial(len(sub)-1),
            arithmetic=[step for step in range(1,83)
                        if accepts([t*step%83 for t in range(83)],g)])
    rng = random.Random(1881)
    keys = []
    count = 0
    for n in (5, 83):
        for rep in range(250):
            deck = rng.sample(range(n), n)
            k = rng.randrange(1,n+1)
            d, s = rng.randrange(n), rng.randrange(n)
            word = rng.choices(range(k),k=75)
            ct, end = encode(deck,word,d,s)
            back, final = encode(mirror(end,k,d,s),[k-1-h for h in reversed(word)],d,s)
            assert back == ct[::-1] and final == mirror(deck,k,d,s)
            keys.append(hashlib.sha256(bytes(deck+[d,s,k])).hexdigest())
            if n==83 and d:
                common=rng.choices(range(k),k=33)
                a=encode(deck,rng.choices(range(k),k=9)+common,d,s)[0]
                b=encode(deck,rng.choices(range(k),k=12)+common,d,s)[0]
                g=extract([-1]+a,10,[-1]+b,13,33)
                assert accepts([deck[t*d%n] for t in range(n)],g)
                count+=1
    return dict(cores=output,keys=keys,physical_pair_checks=count,
        frame='common reset at displayed last cell; body raw [1,length) in descending order; intervals in CORES in original raw coordinates',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'unread_order_anchors.py')})

if __name__ == '__main__':
    print(json.dumps(main()))
