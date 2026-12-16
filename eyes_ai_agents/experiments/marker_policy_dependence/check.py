from itertools import combinations
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for name,h in result["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = {p["name"]:p["groups"] for p in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}


def check(groups,odd):
    adjacency = {v:{v} for v in range(83)}
    for g in groups:
        values = {rows[n][t] for n,t in g}
        for v in values:
            adjacency[v].update(values)
    todo = set(adjacency)
    actual = []
    while todo:
        now = {min(todo)}
        before = set()
        while now!=before:
            before = now
            now = before.union(*(adjacency[v] for v in before))
        todo -= now
        if sum(v in now for v in rows["E4"][1:51]+rows["E5"][1:52])%2:
            actual.append(sorted(now))
    assert sorted(actual)==odd


for case in result["primary"]:
    groups = []
    for i,(a,s,b,t,count) in enumerate(result["maximal"]):
        if case["mask"]>>i&1:
            groups.extend([(a,s+k),(b,t+k)] for k in range(count))
    check(groups,case["odd"])
for name,cases in result["cases"].items():
    groups = [[(n,t+1) for n,t in g] for g in policies[name]]
    for case in cases:
        i = case["group"]
        assert groups[i]==list(map(tuple,case["raw"]))
        check(groups[:i]+groups[i+1:],case["odd"])
for v in (1,14,27,48,52):
    assert all((a==v)==(b==v) for a,b in zip(rows["E4"][51:98],rows["E5"][52:99],strict=True))
print("PASS independent component recomputation and singleton phase replay through the seam")
