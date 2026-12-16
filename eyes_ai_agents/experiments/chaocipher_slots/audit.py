from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
data = json.loads((here/"result.json").read_bytes())
for file,digest in data["hashes"].items():
    assert sha256((root/file).read_bytes()).hexdigest()==digest
n = 83


def normalize(g):
    return min(g[i:]+g[:i] for i in range(len(g)))


def gaps(cards):
    indices = [i for i,c in enumerate(cards) if c]
    return normalize(tuple((b-a)%n for a,b in zip(indices,indices[1:]+indices[:1])))


def cards(g):
    result = [0]*n
    position = 0
    for length in g:
        result[position] = 1
        position += length
    return result


for k in (2,3):
    states = {normalize((*x,n-sum(x))) for x in product(range(1,n),repeat=k-1) if sum(x)<n}
    encoded = {s:cards(s) for s in states}
    for slot in range(1,n):
        inverse = defaultdict(set)
        for state in states:
            original = encoded[state]
            for chosen,val in enumerate(original):
                if not val:
                    continue
                updated = original[chosen+1:]+original[:chosen+1]
                card = updated.pop(2)
                updated.insert(slot,card)
                inverse[gaps(updated)].add(state)
        danger = {state for state in states if 1 in state}
        queue = list(danger)
        for state in queue:
            new = inverse[state]-danger
            queue.extend(new)
            danger.update(new)
        expected = data["results"][str(slot)][str(k)]
        assert len(states)==expected["total"]
        assert len(states-danger)==expected["safe"]
print("PASS: all 164 complete forward graphs")
