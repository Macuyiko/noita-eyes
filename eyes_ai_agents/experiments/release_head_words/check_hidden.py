import hashlib
import json
from itertools import combinations
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
r = json.loads((here/"hidden.json").read_bytes())
for p,h in r["hashes"].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
rows = {n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
base = json.loads((root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]
policies = {p["name"]:p["groups"] for p in base}
policies["caboose"] = json.loads((here/"result.json").read_bytes())["results"]["caboose"]["groups"]
first = {(n,v):row.index(v) for n,row in rows.items() for v in set(row)}
for name,case in r["results"].items():
    actual = set()
    for g in policies[name]:
        for a,b in combinations(map(tuple,g),2):
            for (n,t),(m,u) in ((a,b),(b,a)):
                v = rows[n][t]
                if first[n,v]==t and first.get((m,v),len(rows[m]))>u:
                    actual.add(v)
    assert actual==set(case["hidden"]) and len(actual)==83-case["head_upper"]
    for label,(a,b) in case["reasons"].items():
        v = int(label)
        n,t = a
        m,u = b
        assert first[n,v]==t-1 and first.get((m,v),len(rows[m]))>u-1
        assert any([n,t-1] in g and [m,u-1] in g for g in policies[name])
    assert 66 not in actual
print("PASS independent first-index audit of every forced hidden label")
