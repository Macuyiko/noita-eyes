import hashlib
import json
from itertools import combinations
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/eye_selected_swap/RANK_PLAN.md","experiments/eye_selected_swap/rank.py"]
corpus,policy = [json.loads((root/p).read_bytes()) for p in files[:2]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
assert all(row[1:].count(27)<=1 for row in rows.values())
boundary = {n:row.index(27,1) if 27 in row[1:] else len(row) for n,row in rows.items()}
eyes = {v for n,row in rows.items() for v in row[1:min(boundary[n]+1,len(row)-1)]}
cases = {}
for p in policy["policies"]:
    name = p["name"]
    if name not in ("full139","P4","P4_data"):
        continue
    parent = list(range(83))
    adjacent = {v:set() for v in parent}
    def find(x):
        while x!=parent[x]:
            x=parent[x]
        return x
    forest = []
    for g in p["groups"]:
        cells = [(n,t+1) for n,t in g if t+1<=boundary[n]]
        for (n,t),(m,u) in combinations(cells,2):
            a,b = rows[n][t],rows[m][u]
            adjacent[a].add(b)
            adjacent[b].add(a)
            if find(a)!=find(b):
                parent[find(a)] = find(b)
                forest.append([[n,t],[m,u]])
    unseen = set(adjacent)
    sizes = []
    while unseen:
        reached = {min(unseen)}
        prev = set()
        while reached!=prev:
            prev = reached
            reached = prev.union(*(adjacent[v] for v in prev))
        unseen -= reached
        sizes.append(len(reached))
    assert 83-len(sizes)==len(forest)
    cases[name] = dict(forest=forest,sizes=sorted(sizes,reverse=True))
    print(name, len(eyes),len(forest),cases[name]["sizes"])
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"rank.json").write_text(json.dumps(dict(hashes=hashes,contexts=sorted(eyes),cases=cases))+"\n")
