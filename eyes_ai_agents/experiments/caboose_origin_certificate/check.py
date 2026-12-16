from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for name,h in report["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
def signature(row):
    return tuple(row.index(v) for v in row)

target = (0,1,2,3,4,2,6,0,4)
matches = {(n,t) for n,row in rows.items() for t in range(1,len(row)-8)
           if signature(row[t:t+9])==target}
assert matches=={tuple(c["cell"]) for c in report["anchors"]}
for c in report["anchors"]:
    n,t = c["cell"]
    assert rows[n].index(c["eye"],1)==t and rows[n][t]==c["eye"]
    assert len({rows[a][b] for a,b in matches-{(n,t)}})==c["after_drop"]
for p in report["pairs"]:
    a,s = p["left"]
    b,t = p["right"]
    x,y = rows[a][s:s+9],rows[b][t:t+9]
    assert signature(x[1:])==signature(y[1:])
    assert [k for k in range(1,9) if x[k]==x[0] and y[k]==y[0]]==p["implied_at"]==[7]
assert len({rows[n][t] for n,t in matches})==5
adj = defaultdict(set)
for a,s,b,t,L in json.loads((root/"experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]:
    for k in range(L):
        adj[a,s+k].add((b,t+k))
        adj[b,t+k].add((a,s+k))
max_origins = 0
unseen = set(adj)
while unseen:
    seen = {min(unseen)}
    last = set()
    while seen!=last:
        last = seen
        seen = last.union(*(adj[c] for c in last))
    unseen -= seen
    max_origins = max(max_origins,len({rows[n][t] for n,t in seen
                                      if rows[n].index(rows[n][t],1)==t}))
assert max_origins==report["registered_max"]==3
print("PASS all exact pattern locations, fifteen masked predictions and origin counts")
