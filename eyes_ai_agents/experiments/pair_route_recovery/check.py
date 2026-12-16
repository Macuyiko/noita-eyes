import hashlib
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h

def valid(rows,lookup,width):
    hidden = set(lookup.values())
    paths = {}
    for n,row in rows.items():
        deck = list(range(width))
        word = []
        previous = -1
        for eye in row:
            position = deck.index(eye)
            if position in hidden:
                return None
            word.append(position)
            destination = lookup[previous,eye]
            deck[position],deck[destination] = deck[destination],deck[position]
            previous = eye
        paths[n] = word
    return paths

toy = {"a":[0,1,2,0,1,3]}
keys = sorted({(p,v) for row in toy.values() for p,v in zip([-1]+row,row)})
max_slots = max(len(set(x)) for x in product(range(4),repeat=len(keys))
                if valid(toy,dict(zip(keys,x,strict=True)),4) is not None)
assert max_slots==2 and r["positive"]["status"]=="sat" and r["negative"]["status"]=="unsat"
pos = r["positive"]
assert valid(toy,{(a,b):v for a,b,v in pos["lookup"]},4)==pos["paths"]
corpus = json.loads((root/"data/corpus.json").read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
keys = {(p,v) for row in rows.values() for p,v in zip([-1]+row,row)}
assert r["target"]["contexts"]==len(keys) and sum(map(len,rows.values()))==1027
target = r["target"]
if target["status"]=="sat":
    key = {(a,b):v for a,b,v in target["lookup"]}
    assert set(key)==keys and len(set(key.values()))>=46
    assert valid(rows,key,83)==target["paths"]
    heads = set(x for row in target["paths"].values() for x in row)
    assert len(heads)==83-len(set(key.values()))
    for n,row in rows.items():
        deck = list(range(83))
        previous = -1
        for head,eye in zip(target["paths"][n],row,strict=True):
            assert deck[head]==eye
            hub = key[previous,deck[head]]
            deck[head],deck[hub] = deck[hub],deck[head]
            previous = eye
print("PASS exhaustive toy, corpus contexts and any full encoder replay")
