from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/hidden_bank_partition/PLAN.md",
         "experiments/hidden_bank_partition/run.py"]


def masks(rows,width):
    repeated = [set() for _ in range(width)]
    prefix = [set() for _ in range(width)]
    for row in rows.values():
        seen = set()
        prev = {}
        for i,v in enumerate(row):
            if v not in seen:
                prefix[v].add(sum(1<<x for x in seen))
                seen.add(v)
            else:
                repeated[v].add(sum(1<<x for x in set(row[prev[v]+1:i])))
            prev[v] = i
    def essential(items):
        return [m for m in sorted(items,key=lambda m:(m.bit_count(),m))
                if not any(n!=m and n&m==n for n in items)]
    return [essential(g) for g in repeated],[essential(g) for g in prefix]


def root(bank,mask,repeat,prefix):
    if any(not (b&mask) for v in bank for b in repeat[v]):
        return None
    return next((v for v in bank if all(b&mask for b in prefix[v])),None)


def replay(rows,banks,width):
    hub = {v:h for bank,h in banks for v in bank}
    assert len(hub)==width
    paths = {}
    for n,row in rows.items():
        deck = list(range(width))
        positions = deck[:]
        word = []
        for v in row:
            a,b = positions[v],hub[v]
            assert a!=b
            word.append(a)
            w = deck[b]
            deck[a],deck[b] = w,v
            positions[v],positions[w] = b,a
        deck = list(range(width))
        for a,v in zip(word,row,strict=True):
            assert deck[a]==v
            b = hub[v]
            deck[a],deck[b] = deck[b],deck[a]
        paths[n] = word
    return paths


def main():
    repeat,prefix = masks({"A":[0,1,0],"B":[1,0,1]},3)
    assert root([0,1,2],7,repeat,prefix)==2
    repeat,prefix = masks({"A":[0,0,1]},2)
    assert root([0,1],3,repeat,prefix) is None
    corpus = json.loads((ROOT/FILES[0]).read_bytes())
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    width = 83
    labels = range(width)
    repeat,prefix = masks(rows,width)
    small = []
    minimum = [5]*width
    counts = {}
    for size in (2,3,4):
        found = 0
        for bank in combinations(labels,size):
            mask = sum(1<<v for v in bank)
            h = root(bank,mask,repeat,prefix)
            if h is None:
                continue
            small.append((bank,h,mask))
            found += 1
            for v in bank:
                minimum[v] = min(minimum[v],size)
        counts[size] = found
    maximum = int(sum(Fraction(1,m) for m in minimum))
    rng = random.Random(476001)
    all_mask = (1<<width)-1
    best = []
    for trial in range(128):
        ranked = small[:]
        rng.shuffle(ranked)
        ranked.sort(key=lambda x:len(x[0]))
        used = 0
        picked = []
        for bank,h,mask in ranked:
            if not used&mask:
                picked.append((bank,h,mask))
                used |= mask
        while True:
            rest = tuple(v for v in labels if not (used>>v&1))
            h = root(rest,all_mask^used,repeat,prefix)
            if not rest or h is not None:
                candidate = [(bank,h) for bank,h,_ in picked]
                if rest:
                    candidate.append((rest,h))
                if len(candidate)>len(best):
                    best = candidate
                break
            _,_,mask = picked.pop()
            used ^= mask
    paths = replay(rows,best,width)
    print(counts,maximum,len(best),[len(x) for x,h in best],flush=True)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,counts=counts,minimum=minimum,
                                                   upper=maximum,banks=best,paths=paths),indent=2)+"\n")


if __name__=="__main__":
    main()
