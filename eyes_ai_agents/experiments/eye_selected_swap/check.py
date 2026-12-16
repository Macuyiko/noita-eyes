from collections import defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for p,h in report["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
corpus = json.loads((root/"data/corpus.json").read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
policy = {p["name"]:p["groups"] for p in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}
states = [(n,t) for n,row in rows.items() for t in range(len(row)+1)]
moves = {}
phases = {}
for i,(n,t) in enumerate(states):
    if t<len(rows[n]):
        q = rows[n][:t].count(27)%2
        phases[n,t] = q
        moves[i,i+1] = moves[i+1,i] = (q,rows[n][t])
for name,case in report["cases"].items():
    parent = list(range(83*len(states)))
    def find(x):
        while x!=parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for x,y,reason in case["anchors"]:
        n,t = states[x//83]
        m,u = states[y//83]
        if reason[0]=="reset":
            assert t==u==0 and x%83==y%83
        else:
            group = policy[name][reason[1]]
            assert [n,t] in group and [m,u] in group
            assert phases[n,t]==phases[m,u] and x%83==rows[n][t] and y%83==rows[m][u]
        parent[find(y)] = find(x)
    # Match representative convention used by the producer.
    parent = list(range(83*len(states)))
    for x,y,_ in case["anchors"]:
        parent[find(x)] = find(y)
    for x,y,(a,b,c,d,i,j) in case["result"]["trace"]:
        assert moves[a,b]==moves[c,d]
        assert find(83*a+i)==find(83*c+j)
        assert x==83*b+i and y==83*d+j
        parent[find(x)] = find(y)
    if case["result"]["status"]=="COLLISION":
        x,y = case["result"]["collision"]
        assert x!=y and x//83==y//83 and find(x)==find(y)
        continue
    decks = [[find(83*i+v) for v in range(83)] for i in range(len(states))]
    present = defaultdict(set)
    for i,deck in enumerate(decks):
        assert len(set(deck))==83
        for slot in deck:
            present[slot].add(i)
    for key,clique in case["support"]:
        pairs = {tuple(sorted((x,y))) for (a,b),k in moves.items() if list(k)==key
                 for x,y in zip(decks[a],decks[b],strict=True)}
        def distinct(a,b):
            return a!=b and bool(present[a]&present[b])
        for a,b in clique:
            assert (a,b) in pairs and distinct(a,b)
        for (a,b),(c,d) in combinations(clique,2):
            assert (distinct(a,c) or distinct(b,d)) and (distinct(a,d) or distinct(b,c))
print("PASS independent anchor, transport, and any support or collision certificates")
