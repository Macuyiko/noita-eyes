from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.eye_swap_physical.run import fit

WIDTH = 3
TRIGGER = 2
contexts = list(product(range(2),range(WIDTH)))
swaps = [(0,0),(0,1),(0,2),(1,2)]


def feasible(rows, groups, key, rank):
    if len({key[0,c] for c in range(WIDTH)}-{(0,0)}) < rank:
        return False
    positions = {}
    for name,row in rows.items():
        deck = list(range(WIDTH))
        phase = 0
        for t,value in enumerate(row):
            positions[name,t] = phase,deck.index(value)
            a,b = key[phase,value]
            deck[a],deck[b] = deck[b],deck[a]
            phase ^= value==TRIGGER
    for correspondence in ((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)):
        labels = {c:correspondence.index(s) if q else s for c,(q,s) in positions.items()}
        if all(len({labels[cell] for cell in group})==1 for group in groups):
            return True
    return False


rng = random.Random(463002)
fixtures = []
for trial in range(8):
    key = {(q,v):rng.choice(swaps) for q,v in contexts}
    alphabet = (1,2,0)
    groups = defaultdict(list)
    rows = {}
    for name in ("A","B"):
        deck = list(range(WIDTH))
        q = 0
        row = []
        for t in range(8):
            s = rng.randrange(WIDTH)
            groups[s].append((name,t))
            v = deck[alphabet[s] if q else s]
            row.append(v)
            a,b = key[q,v]
            deck[a],deck[b] = deck[b],deck[a]
            q ^= v==TRIGGER
        rows[name] = row
    if trial%2:
        # Add a deliberately false equality across two known distinct inputs.
        groups[3].extend([groups[0][0],groups[1][0]])
    groups = list(groups.values())
    rank = trial%3
    # Include the whole lookup in brute force, including unused contexts.
    # Rank only counts observed phase-zero contexts in the solver.
    seen = set()
    for row in rows.values():
        for v in row:
            seen.add(v)
            if v==TRIGGER:
                break
    if len(seen)!=WIDTH:
        rank = 0
    expected = any(feasible(rows,groups,dict(zip(contexts,candidate,strict=True)),rank)
                   for candidate in product(swaps,repeat=len(contexts)))
    measured = fit(rows,groups,WIDTH,TRIGGER,10,rank)
    assert measured["status"]==("sat" if expected else "unsat")
    fixtures.append(dict(rows=rows,groups=groups,rank=rank,expected=expected,
                         actual=measured["status"]))
(HERE/"oracle.json").write_text(json.dumps(fixtures,indent=2)+"\n")
print("PASS eight independent exhaustive three-card comparisons",
      sum(f["expected"] for f in fixtures),"SAT")
