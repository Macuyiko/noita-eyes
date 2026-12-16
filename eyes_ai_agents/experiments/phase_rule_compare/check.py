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
policy = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
groups = next(p["groups"] for p in policy["policies"] if p["name"]=="full139")
prior = json.loads((root/"experiments/toggle27_reset/result.json").read_bytes())
states = [(n,t) for n,row in rows.items() for t in range(len(row)+1)]
slots = 83*len(states)
node = {(n,t):83*i for i,(n,t) in enumerate(states)}
labels = {tuple(c):i for i,g in enumerate(groups) for c in g}
gates = {"clock":{(n,t):t%2 for n,t in states},
         "mixed":{(n,t):int(n=="E4" and t>=33) for n,t in states},
         "27":{(n,t):rows[n][:t].count(27)%2 for n,t in states}}

def read(cell):
    n,t = cell
    return node[n,t]+rows[n][t]

witnesses = {}
for branch in report["cases"]:
    cover,part = branch["cover"],branch["partition"]
    selected = {labels["E4",t-1]:b for t,b in zip(cover,part,strict=True)}
    fixed = [g for i,g in enumerate(groups) if i not in selected]
    merged = fixed+[[c for i,b in selected.items() if b==j for c in groups[i]] for j in sorted(set(part))]
    base = [(read(g[0]),read(c)) for g in fixed for c in g[1:]]
    reset = [(node[tuple(a)]+v,node[tuple(b)]+v) for a,b in prior["links"] for v in range(83)]
    masks = {}
    for name,gate in gates.items():
        offset = gate["E4",cover[0]-1]
        switches = [(read(c),slots+(b^gate[tuple(c)]^offset)) for i,b in selected.items() for c in groups[i]]
        masks[name] = dict(switches)
        parent = list(range(slots+2))
        def find(x):
            while x!=parent[x]:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        outcome = branch["cases"][name]
        anchors = base+switches+reset if name=="27" else base+reset+switches
        for x,y,reason in outcome["result"]["trace"]:
            if reason[0]=="anchor":
                assert (x,y)==anchors[reason[1]]
            else:
                assert reason[0]=="transport"
                _,i,a,b = reason
                assert find(a)==find(b)
                assert x-a==y-b and abs(x-a)==83 and x%83==a%83 and y%83==b%83
                left = min(x,a)//83
                right = min(y,b)//83
                assert list(states[left]) in merged[i] and list(states[right]) in merged[i]
            u,v = sorted((find(x),find(y)))
            parent[v] = u
        if outcome["status"]=="COLLISION":
            x,y = outcome["result"]["collision"]
            assert x!=y and x//83==y//83 and find(x)==find(y)
        else:
            assert all(len({find(base+i) for i in range(83)})==83 for base in node.values())
            assert find(slots)!=find(slots+1)
            known = {find(read(g[0])) for g in fixed}
            expected = "NO_COLLISION"
            if known&{find(slots),find(slots+1)}:
                expected = "OVERLAP"
            else:
                for n,row in rows.items():
                    for t,v in enumerate(row[:-1],1):
                        active = known|{find(slots+(b^gate[n,t]^offset)) for b in set(part)}
                        if find(node[n,t]+v) in active:
                            expected = "FORCED_DOUBLE"
            assert outcome["status"]==expected
    for a,b in (("clock","mixed"),("clock","27"),("mixed","27")):
        assert ([a,b] in branch["matches"])==(masks[a]==masks[b])
        unequal = sorted(x for x in masks[a] if masks[a][x]!=masks[b][x])
        witnesses[a,b] = witnesses.get((a,b),set())|{states[x//83] for x in unequal}
print("PASS independent anchors, unions, and terminal screens")
for k,v in witnesses.items():
    print(k,len(v),sorted((n,t+1) for n,t in v)[:6])
