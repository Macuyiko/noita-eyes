from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"result.json").read_bytes())
for name,digest in saved["hashes"].items():
    assert sha256((root/name).read_bytes()).hexdigest()==digest
n = 83


def rotations(gaps):
    return min(gaps[i:]+gaps[:i] for i in range(len(gaps)))


def encode(gaps):
    flags = [0]*n
    at = 0
    for gap in gaps:
        flags[at] = 1
        at += gap
    assert at==n
    return flags


def next_deck(flags,index):
    rotated = flags[index+1:]+flags[:index+1]
    return rotated[:2]+rotated[3:42]+rotated[2:3]+rotated[42:]


def gaps(flags):
    indices = [i for i,x in enumerate(flags) if x]
    return rotations(tuple((b-a)%n for a,b in zip(indices,indices[1:]+indices[:1])))


for k in (2,3):
    states = {rotations((*tail,n-sum(tail))) for tail in product(range(1,n),repeat=k-1)
              if sum(tail)<n}
    parents = defaultdict(set)
    for state in states:
        flags = encode(state)
        for i,x in enumerate(flags):
            if x:
                parents[gaps(next_deck(flags,i))].add(state)
    reachable = {s for s in states if 1 in s}
    todo = list(reachable)
    for s in todo:
        for p in parents[s]-reachable:
            reachable.add(p)
            todo.append(p)
    entry = saved["results"][str(k)]
    assert len(states)==entry["states"]
    assert len(states-reachable)==entry["safe"]
    for start,index,end in entry["path"]:
        flags = [int(i in start) for i in range(n)]
        assert gaps(next_deck(flags,index))==gaps([int(i in end) for i in range(n)])

corpus = json.loads((root/"data/corpus.json").read_bytes())["full"]
assert len({r[0] for r in corpus.values()})==9
cohort = [corpus[name] for name in ("E1","W1","E2")]
assert len({tuple(r[1:25]) for r in cohort})==1
assert len({r[25] for r in cohort})==3
print("PASS: literal graph and common-reset minimum inputs 9/3")
