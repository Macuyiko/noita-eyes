import hashlib
import json
from collections import defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"result.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = {n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
for name,result in r["results"].items():
    if result["status"]!="sat":
        continue
    active = set(result["active"])
    assert len(active)==37
    by_prefix = {}
    by_branch = defaultdict(dict)
    for n,row in rows.items():
        word = result["paths"][n]
        assert set(word)<=active
        for t,v in enumerate(row):
            h = word[t]
            earlier = [i for i in range(t) if row[i]==v]
            if earlier:
                assert h in word[earlier[-1]+1:t]
            elif v in active:
                assert h==v
            else:
                assert h in word[:t]
            prefix = tuple(row[:t])
            assert by_prefix.setdefault(prefix+(v,),h)==h
            assert by_branch[prefix].setdefault(v,h)==h
    assert all(len(g)==len(set(g.values())) for g in by_branch.values())
    assert all(len({result["paths"][n][t] for n,t in g})==1 for g in result["groups"])
    physical = result["replay"]
    if physical["status"]!="replay":
        continue
    prefix_routes,context_routes = defaultdict(set),defaultdict(set)
    for n,row in rows.items():
        positions = list(range(83))
        for t,(v,head,destination) in enumerate(zip(row,result["paths"][n],physical["routes"][n],strict=True)):
            assert positions[v]==head and destination not in active
            positions = [destination if x==head else head if x==destination else x for x in positions]
            prefix_routes[tuple(row[:t+1])].add(destination)
            context_routes[(row[t-1] if t else -1,v)].add(destination)
    assert physical["prefix_conflicts"]==sum(len(v)>1 for v in prefix_routes.values())
    assert physical["pair_conflicts"]==sum(len(v)>1 for v in context_routes.values())
print("PASS independent head chronology and any physical schedules")
