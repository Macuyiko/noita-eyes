import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
rows = {n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
raw = json.loads((here/"result.json").read_bytes())
fixed = json.loads((here/"fixed.json").read_bytes())
domain = json.loads((here/"domains.json").read_bytes())
for report in (raw,fixed,domain):
    for name,h in report["hashes"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
assert [c["status"] for c in raw["controls"]]==["sat","unsat"]
assert all(c["status"]=="unknown" for c in raw["results"].values())
for name,c in fixed["results"].items():
    active = set(c["active"])
    allowed = {(n,t):({v} if v in active and row.index(v)==t else set(active))
               for n,row in rows.items() for t,v in enumerate(row)}
    groups = {frozenset(map(tuple,g)) for g in c["groups"]}
    for cell,new,reason in domain["results"][name]["history"]:
        n,t = cell = tuple(cell)
        kind = reason[0]
        if kind=="release":
            earlier = [j for j in range(t) if rows[n][j]==rows[n][t]]
            assert earlier or rows[n][t] not in active
            options = [(n,j) for j in range(earlier[-1]+1 if earlier else 0,t)]
            assert options==list(map(tuple,reason[1]))
            keep = set().union(*(allowed[q] for q in options))
        elif kind=="equal":
            g = list(map(tuple,reason[1]))
            assert cell in g
            assert frozenset(g) in groups or len({tuple(rows[a][:s+1]) for a,s in g})==1
            keep = set.intersection(*(allowed[q] for q in g))
        else:
            assert kind=="distinct"
            a,s = q = tuple(reason[1])
            assert rows[n][:t]==rows[a][:s] and rows[n][t]!=rows[a][s]
            assert len(allowed[q])==1
            keep = active-allowed[q]
        assert allowed[cell]&keep==set(new)
        if not new and all(allowed.values()) and kind=="equal":
            print(name,"first empty raw",n,t+1,"prior domains",
                  [(a,s+1,sorted(allowed[a,s])) for a,s in g])
        allowed[cell] = set(new)
    assert not allowed[tuple(domain["results"][name]["empty"])]
print("PASS all domain deductions and exact reset-set contradictions")
