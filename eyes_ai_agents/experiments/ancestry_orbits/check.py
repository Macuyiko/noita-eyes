from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policy = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
groups = {p["name"]:[[(n,t+1) for n,t in g] for g in p["groups"]]
          for p in policy["policies"] if p["name"] in ("full139","P4","P4_data")}
phases = {(n,t):row[1:t].count(27)%2 for n,row in rows.items() for t in range(1,len(row))}
for entry in r["results"]:
    lag = entry["lag"]
    ancestry = {}
    for (n,t) in phases:
        row = rows[n]
        value = row[t]
        if lag:
            for i in range(t-1,lag,-1):
                a,b = row[i],row[i-lag]
                if value==a:
                    value=b
                elif value==b:
                    value=a
        ancestry[n,t] = value
    for name,case in entry["cases"].items():
        adj = {v:set() for v in range(83)}
        for g in groups[name]:
            for a,b in combinations(g,2):
                if phases[a]==phases[b]:
                    x,y = ancestry[a],ancestry[b]
                    adj[x].add(y)
                    adj[y].add(x)
        unseen = set(adj)
        parts = []
        while unseen:
            reachable = {min(unseen)}
            prev = set()
            while reachable!=prev:
                prev = reachable
                reachable = prev.union(*(adj[v] for v in prev))
            parts.append(sorted(reachable))
            unseen -= reachable
        assert sorted(parts)==sorted(case["piles"])
        w = case["collision"]
        if w:
            a,b,start,end = w
            assert rows[a][start:end]==rows[b][start:end]
            for t in (start,end):
                assert phases[a,t]==phases[b,t]
                assert any((a,t) in g and (b,t) in g for g in groups[name])
            assert (ancestry[a,start]==ancestry[a,end]) != (ancestry[b,start]==ancestry[b,end])
print("PASS independent components and all lag conflict witnesses")
