from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here/"result.json").read_bytes())
for file,h in report["hashes"].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==h
rows = {n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
assert sum(map(len,rows.values()))==1027
for case in report["results"]:
    tags = {}
    for n,row in rows.items():
        symbols = [(-1,-1,-1)]+[(v//25,v//5%5,v%5) for v in row]
        tags[n] = [tuple(d[i] for i in case["fields"]) for d in
                   [symbols[t]+symbols[t+1]+(t%2,) for t in range(len(row))]]
    keys = sorted(set().union(*map(set,tags.values())))
    assert len(keys)==case["keys"]
    clauses = set()
    initial = defaultdict(set)
    for n,row in rows.items():
        for v in set(row):
            hits = [i for i,x in enumerate(row) if x==v]
            initial[v].add(frozenset(tags[n][:hits[0]]))
            for s,t in zip(hits,hits[1:]):
                a = tags[n][s]
                b = frozenset(tags[n][s+1:t])
                if a not in b:
                    clauses.add((a,b))
    clauses = sorted(clauses,key=lambda e:(e[0],sorted(e[1])))
    components = {k:k for k in keys}
    for index,u,v in case["merges"]:
        a,b = clauses[index]
        u,v = tuple(u),tuple(v)
        assert components[a]==u and {components[x] for x in b}=={v} and u!=v
        components = {k:(v if owner==u else owner) for k,owner in components.items()}
    roots = sorted(set(components.values()))
    assert roots==list(map(tuple,case["classes"]))
    number = {r:i for i,r in enumerate(roots)}
    def mask(vals):
        return sum(1<<i for i in {number[components[v]] for v in vals})
    necessary = defaultdict(set)
    for a,b in clauses:
        if mask([a])&mask(b)==0:
            necessary[number[components[a]]].add(mask(b))
    before = [tuple(mask(p) for p in xs) for xs in initial.values() if frozenset() not in xs]
    minimum = [4]*len(roots)
    for size,expected in enumerate(case["counts"],1):
        got = 0
        for group in combinations(range(len(roots)),size):
            bits = sum(1<<i for i in group)
            if all(bits&v for i in group for v in necessary[i]) and any(all(bits&v for v in p) for p in before):
                got += 1
                for v in group:
                    minimum[v] = min(minimum[v],size)
        assert got==expected
    assert minimum==case["minimum"]
    assert int(sum(Fraction(1,m) for m in minimum))==case["upper"]
assert len(report["results"])==35
print("PASS independent masks, forced merges, class counts and packing bounds")
