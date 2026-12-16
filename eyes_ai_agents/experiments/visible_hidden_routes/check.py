import hashlib
from itertools import combinations
import json
from pathlib import Path

import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"two.json").read_bytes())
for p,h in report["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
full = json.loads((root/"data/corpus.json").read_bytes())["full"]
def d(x):
    return x//25,x//5%5,x%5
checked = 0
for case in report["results"]:
    mask = case["mask"]
    features = {}
    for n,row in full.items():
        features[n] = []
        for t,v in enumerate(row[1:],1):
            context = ((-1,-1,-1) if t==1 else d(row[t-1]))+d(v)+((t-1)%2,)
            features[n].append(tuple(x for i,x in enumerate(context) if mask>>i&1))
    key = {tuple(k):v for k,v in case["lookup"]}
    reservoirs = {int(k):v for k,v in case["hidden"].items()}
    assert len(set(reservoirs.values()))==len(reservoirs)==case["upper"]==case["lower"]
    keys = sorted(key)
    equal = {(a,b):z3.Bool(f"e{i}") for i,(a,b) in enumerate(combinations(keys,2))}
    def same(a,b):
        return z3.BoolVal(True) if a==b else equal[min(a,b),max(a,b)]
    solver = z3.Solver()
    solver.set(timeout=5000)
    for a,b,c in combinations(keys,3):
        x,y,z = same(a,b),same(a,c),same(b,c)
        solver.add(z3.Implies(z3.And(x,y),z),z3.Implies(z3.And(x,z),y),z3.Implies(z3.And(y,z),x))
    reps = [z3.And(*(z3.Not(same(a,b)) for b in keys[:i])) for i,a in enumerate(keys)]
    for n,row in full.items():
        last = {}
        deck = list(range(83))
        hubs = set(reservoirs.values())
        for i,(v,head) in enumerate(zip(row[1:],case["paths"][n],strict=True)):
            tag = features[n][i]
            assert deck[head]==v and head not in hubs
            dest = reservoirs[key[tag]]
            deck[head],deck[dest] = deck[dest],deck[head]
            if v in last:
                old = last[v]
                a = features[n][old]
                options = features[n][old+1:i]
                assert key[a] in [key[k] for k in options]
                solver.add(z3.Or(*(same(a,b) for b in set(options))))
            last[v] = i
    assert solver.check(z3.AtLeast(*reps,case["upper"]+1))==z3.unsat
    checked += 1
print("PASS independent transitive-equivalence bounds and",checked,"physical encoder replays")
