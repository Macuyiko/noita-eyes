"""Conditional opening-order calibration of the N1860 necessary constraints."""
from collections import Counter
import itertools
import hashlib
import json
from pathlib import Path
import random

from clock_second_trigger import solve

HERE = Path(__file__).resolve().parent


def cutoff(rows):
    # 18 denotes right censoring: no contradiction through 17 body cells.
    low, high = 0, 18
    while high-low > 1:
        middle = (low+high)//2
        if solve(rows,middle) is None:
            high = middle
        else:
            low = middle
    return high


def controls(rows, size, rng):
    blocks = [tuple(range(i,i+size)) for i in range(2,17,size)]
    seen = set()
    orders = (itertools.permutations(blocks) if size==3 else
              (rng.sample(blocks,len(blocks)) for _ in range(100000)))
    for perm in orders:
        perm = list(perm)
        order = (0,1)+sum(perm,())
        if order in seen or perm == blocks:
            continue
        shuffled = [[r[i] for i in order] for r in rows]
        if any(a==b for r in shuffled for a,b in zip(r,r[1:])):
            continue
        seen.add(order)
        yield order,shuffled
        if size==1 and len(seen)>=100:
            return


def main():
    source = HERE.parent/'data/corpus.json'
    rows = [r[1:18] for r in json.loads(source.read_bytes())['full'].values()]
    target = cutoff(rows)
    assert target==17
    results={}
    for size in (1,3):
        records=[]
        for order,shuffled in controls(rows,size,random.Random(1861+size)):
            records.append([order,cutoff(shuffled)])
        results[size]=dict(histogram=dict(Counter(record[1] for record in records)),records=records)
    return dict(target=target,results=results,frame='raw [1,18), fixed raw [1,3); cutoff 18 = right censored',
                key='no fitted key; permutations recorded; rng seed 1861+block size',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'clock_second_trigger.py')})

if __name__=='__main__':
    print(json.dumps(main()))

