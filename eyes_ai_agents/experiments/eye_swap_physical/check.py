import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for name,digest in result["hashes"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
corpus = json.loads((root/"data/corpus.json").read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
policy = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())
groups = next(x["groups"] for x in policy["policies"] if x["name"]=="full139")
contexts = {}
for n,row in rows.items():
    before = []
    for t,v in enumerate(row):
        q = before.count(27)%2
        contexts[n,t] = (tuple(before),q,v)
        before.append(v)
prefixes = {tuple(row[:i]) for row in rows.values() for i in range(1,len(row)+1)}
traces = set()
for g in groups:
    for n,t in g:
        prefix,_,v = contexts[n,t]
        traces.update((prefix[:i],v) for i in range(1,len(prefix)+1))
target = result["result"]
assert target["prefixes"]==len(prefixes)
assert target["positions"]==len(traces)
assert len(prefixes)==918 and len(traces)==14625
assert [c["status"] for c in result["controls"]]==["sat","unsat"]
if target["status"]=="sat":
    key = {(q,v):(a,b) for q,v,a,b in target["key"]}
    mapping = target["replay"]
    assert sorted(mapping)==list(range(83))
    assert len({(a,b) for (q,v),(a,b) in key.items() if q==0 and a!=b})>=75
    symbols = {}
    for n,row in rows.items():
        positions = list(range(83))
        for t,v in enumerate(row):
            _,q,_ = contexts[n,t]
            symbols[n,t] = mapping.index(positions[v]) if q else positions[v]
            a,b = key[q,v]
            assert 0<=a<=b<83
            positions = [b if x==a else a if x==b else x for x in positions]
    assert all(len({symbols[tuple(c)] for c in g})==1 for g in groups)
print("PASS independent corpus-prefix accounting and reported controls")
