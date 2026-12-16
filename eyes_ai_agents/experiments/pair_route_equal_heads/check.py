from functools import cache
import hashlib
from itertools import combinations,product
import json
from pathlib import Path


here = Path(__file__).resolve().parent
root = here.parents[1]
o = json.loads((here/"origins.json").read_bytes())
for p,h in o["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
corpus = json.loads((root/"data/corpus.json").read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
p = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
groups = {c["name"]:c["groups"] for c in p["policies"]}
groups["caboose"] = [[(n,t-1+i+(2 if n=="W1" and i>=12 else 0))
                       for n,t in [("E2",45),("E2",80),("W1",40),("W1",70)]]
                      for i in range(24)]
old = set(json.loads((root/"experiments/pair_route_construction/split.json").read_bytes())["candidate"]["hidden"])
for name,c in o["results"].items():
    demands = []
    for group in groups[name]:
        eyes = {rows[n][t] for n,t in group if rows[n].index(rows[n][t])==t}
        if len(eyes)>1:
            demands.append(sorted(eyes))
    assert demands==c["demands"]
    edges = frozenset(e for d in demands for e in combinations(d,2))
    forced = {b if a==66 else a for a,b in edges if 66 in (a,b)}
    assert 66 not in forced
    edges = frozenset(e for e in edges if not forced.intersection(e))

    @cache
    def cover(edges):
        if not edges:
            return 0
        adj = {}
        for a,b in edges:
            adj.setdefault(a,set()).add(b)
            adj.setdefault(b,set()).add(a)
        v = max(adj,key=lambda k:(len(adj[k]),-k))
        neighbors = adj[v]
        return min(1+cover(frozenset(e for e in edges if v not in e)),
                   len(neighbors)+cover(frozenset(e for e in edges if not (neighbors|{v}).intersection(e))))

    for mode in ("minimum","repair"):
        candidate = set(c[mode]["hidden"])
        goal = c[mode]["value"]
        assert 66 not in candidate and all(len(set(d)-candidate)<=1 for d in demands)
        if mode=="repair":
            assert len(candidate)==46 and len(candidate-old)==goal
            restricted = frozenset(e for e in edges if not old.intersection(e))
            optimum = len(forced-old)+cover(restricted)
        else:
            assert len(candidate)==goal
            optimum = len(forced)+cover(edges)
        assert optimum==goal, (name,mode,optimum,goal)
    print(name,"independent cover bounds pass",cover.cache_info().currsize,flush=True)

def physical(rows,key,width):
    hidden = set(key.values())
    paths = {}
    for n,row in rows.items():
        pos = list(range(width))
        previous = -1
        path = []
        for eye in row:
            if pos[eye] in hidden:
                return None
            path.append(pos[eye])
            dest = key[previous,eye]
            pos = [dest if x==pos[eye] else pos[eye] if x==dest else x for x in pos]
            previous = eye
        paths[n] = path
    return paths

r = json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
tiny = {"a":[0,1,2,0,1,3]}
keys = sorted(set(zip([-1]+tiny["a"],tiny["a"])))
assert any((w:=physical(tiny,dict(zip(keys,values,strict=True)),4)) is not None and w["a"][0]==w["a"][2]
           for values in product(range(4),repeat=len(keys)))
pos = r["positive"]
assert physical(tiny,{(a,b):v for a,b,v in pos["lookup"]},4)==pos["paths"]
assert r["negative"]["status"]=="unsat"
for name,case in r["results"].items():
    assert case["groups"]==[[list(c) for c in g] for g in groups[name]]
    if case["status"]=="sat":
        key = {(a,b):v for a,b,v in case["lookup"]}
        assert len(set(key.values()))>=46
        path = physical(rows,key,83)
        assert path==case["paths"]
        assert all(len({path[n][t] for n,t in g})==1 for g in groups[name])
print("PASS independent initial-card optima, controls and any target physical keys")
