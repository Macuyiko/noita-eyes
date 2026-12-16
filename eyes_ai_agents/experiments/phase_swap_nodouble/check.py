import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
local = json.loads((here/"result.json").read_bytes())
partners = json.loads((here/"partners.json").read_bytes())
for report in (local,partners):
    for p,h in report["hashes"].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
groups = next(x["groups"] for x in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"] if x["name"]=="full139")
groups = [set((n,t+1) for n,t in g) for g in groups]
group_id = {c:i for i,g in enumerate(groups) for c in g}

def phase(gate,n,t):
    if gate=="clock":
        return t%2
    if gate=="27":
        return rows[n][1:t+1].count(27)%2
    return int(n=="E4" and t>=33)

for case in local["results"]:
    labels = {group_id["E4",t]:b for t,b in zip(case["cover"],case["partition"],strict=True)}
    for gate,data in case["cases"].items():
        for symbol,record in data.items():
            label = int(symbol)
            expected = {(n,t,label^phase(gate,n,t-1),
                         tuple(sorted(b^phase(gate,n,t) for b in set(labels.values()))))
                        for i,b in labels.items() if b==label for n,t in groups[i] if t+1<len(rows[n])}
            assert expected=={(n,t,slot,tuple(active)) for n,t,slot,active in record["reads"]}
            verified = []
            for a,b in ((0,0),*combinations(range(4),2)):
                table = list(range(4))
                table[a],table[b] = table[b],table[a]
                if all(table[slot] not in active for _,_,slot,active in expected):
                    verified.append([a,b])
            assert verified==record["possible"]

for case in partners["results"]:
    gate = case["gate"]
    cert = case["certificate"]
    n = cert["panel"]
    s,t = cert["first"]
    assert group_id[n,s]==group_id[n,t]
    assert all(rows[n].index(rows[n][j],1)==j for j in (s,t))
    path = list(map(tuple,cert["path"]))
    assert path[0]==(n,s) and path[-1][0]==n and path[-1][1]<s
    switched = {group_id["E4",j] for j in case["cover"]}
    for cell in path:
        g = group_id[cell]
        assert g not in switched
        assert {phase(gate,a,i) for a,i in groups[g] if i+1<len(rows[a])}=={0,1}
    for a,b in zip(path,path[1:]):
        assert group_id[a]==group_id[b] or (a[0]==b[0] and rows[a[0]][a[1]]==rows[b[0]][b[1]])
print("PASS independent read-live sets, all endpoint options and twelve protected paths")
