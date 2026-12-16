from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path

import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
return_only = json.loads((here/"result.json").read_bytes())
physical = json.loads((here/"physical.json").read_bytes())
for r in (return_only,physical):
    for path,h in r["hashes"].items():
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h
rows = {n:r[1:] for n,r in json.loads((root/"data/corpus.json").read_bytes())["full"].items()}
for name in ("current","previous"):
    features = {n:r if name=="current" else [-1]+r[:-1] for n,r in rows.items()}
    domain = sorted(set().union(*map(set,features.values())))
    num = {v:i for i,v in enumerate(domain)}
    clauses = defaultdict(set)
    initial = defaultdict(list)
    for n,row in rows.items():
        f = features[n]
        for v in set(row):
            occurrences = [i for i,w in enumerate(row) if w==v]
            initial[v].append(sum(1<<num[w] for w in set(f[:occurrences[0]])))
            for s,t in zip(occurrences,occurrences[1:]):
                clauses[f[s]].add(sum(1<<num[w] for w in set(f[s+1:t])))
    any_routes,physical_routes = [],[]
    for size in range(1,5):
        for group in combinations(domain,size):
            mask = sum(1<<num[v] for v in group)
            if any(not need&mask for k in group for need in clauses[k]):
                continue
            any_routes.append(group)
            if any(all(mask&before for before in initial[v]) for v in initial):
                physical_routes.append(group)
    if name=="current":
        assert [g for g in any_routes if len(g)==1]==[(0,),(27,)]
    for report,groups in ((return_only,any_routes),(physical,physical_routes)):
        case = report["results"][name]
        assert case["counts"]==[sum(len(g)==i for g in groups) for i in range(1,5)]
        minimum = {v:min([len(g) for g in groups if v in g]+[5]) for v in domain}
        assert minimum=={int(v):s for v,s in case["minimum"].items()}
        bound = int(sum(Fraction(1,s) for s in minimum.values()))
        for needed,status in case["decisions"]:
            assert needed==5*bound-len(domain)
            if status=="unsat":
                bound -= 1
        assert bound==case["upper"]
        if any(status=="unsat" for _,status in case["decisions"]):
            # Check the final failed threshold using integer 0/1 selectors.
            threshold = 5*(bound+1)-len(domain)
            z = [z3.Int(f"z{i}") for i,g in enumerate(groups)]
            solver = z3.Solver()
            solver.set(timeout=10000)
            solver.add(*(z3.Or(x==0,x==1) for x in z))
            for v in domain:
                terms = [x for x,g in zip(z,groups,strict=True) if v in g]
                if terms:
                    solver.add(z3.Sum(*terms)<=1)
            solver.add(z3.Sum(*(x*(5-len(g)) for x,g in zip(z,groups,strict=True)))>=threshold)
            assert solver.check()==z3.unsat
        witness = case["witness"]
        key = {v:i for i,g in enumerate(witness["groups"]) for v in g}
        hubs = {int(r):v for r,v in witness["hidden"].items()}
        assert len(set(hubs.values()))==len(hubs)
        for n,row in rows.items():
            deck = list(range(83))
            for t,(head,v) in enumerate(zip(witness["paths"][n],row,strict=True)):
                assert deck[head]==v and head not in hubs.values()
                h = hubs[key[features[n][t]]]
                deck[head],deck[h] = deck[h],deck[head]
print("PASS independent class counts, proved packing bounds and physical encoder replay")
