from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import sys

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.visible_hidden_routes.run import constraints,slots,replay

FILES = ["data/corpus.json","experiments/visible_hidden_routes/run.py",
         "experiments/whole_eye_routes/PLAN.md","experiments/whole_eye_routes/run.py"]


def small_classes(keys,req):
    domain = sorted(set(keys.values()))
    index = {v:i for i,v in enumerate(domain)}
    needs = defaultdict(set)
    for a,options in req:
        needs[a].add(sum(1<<index[x] for x in options))
    def eligible(group,mask):
        return all(mask&options for v in group for options in needs[v])
    small = []
    minimum = {v:5 for v in domain}
    counts = []
    for k in range(1,5):
        count = 0
        for group in combinations(domain,k):
            mask = sum(1<<index[v] for v in group)
            if eligible(group,mask):
                small.append((group,mask))
                count += 1
                for v in group:
                    minimum[v] = min(minimum[v],k)
        counts.append(count)
    return domain,small,minimum,counts,eligible


def packing(domain,small,upper):
    variables = [z3.Bool(f"b{i}") for i in range(len(small))]
    solver = z3.Solver()
    solver.set(timeout=5000)
    for v in domain:
        flags = [x for (g,_),x in zip(small,variables,strict=True) if v in g]
        if len(flags)>1:
            solver.add(z3.AtMost(*flags,1))
    savings = [(x,5-len(g)) for (g,_),x in zip(small,variables,strict=True)]
    decisions = []
    while 5*upper>len(domain):
        need = 5*upper-len(domain)
        status = solver.check(z3.PbGe(savings,need))
        decisions.append([need,str(status)])
        if status!=z3.unsat:
            break
        upper -= 1
    return upper,decisions


def construct(rows,keys,domain,small,eligible):
    rng = random.Random(478001)
    full = (1<<len(domain))-1
    best = []
    best_key = None
    for _ in range(128):
        ranked = small[:]
        rng.shuffle(ranked)
        ranked.sort(key=lambda c:len(c[0]))
        used = 0
        chosen = []
        for g,mask in ranked:
            if not used&mask:
                chosen.append((g,mask))
                used |= mask
        while len(chosen)+1>len(best):
            rest = tuple(v for i,v in enumerate(domain) if not used>>i&1)
            if eligible(rest,full^used):
                groups = [g for g,_ in chosen]+([rest] if rest else [])
                mapping = {v:i for i,g in enumerate(groups) for v in g}
                route = {c:mapping[k] for c,k in keys.items()}
                hidden = slots(rows,route,83)
                if hidden is not None:
                    best = groups
                    best_key = (hidden,replay(rows,route,hidden,83))
                    break
            if not chosen:
                break
            _,mask = chosen.pop()
            used ^= mask
    assert best_key is not None
    return dict(groups=best,hidden=best_key[0],paths=best_key[1])


def main():
    toy = {("A",0):0,("A",1):1,("A",2):0}
    assert small_classes(toy,constraints({"A":[0,1,0]},toy))[3]==[1,1,0,0]
    corpus = json.loads((ROOT/FILES[0]).read_bytes())
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results = {}
    for prev in (False,True):
        name = "previous" if prev else "current"
        keys = {(n,t):((-1 if not t else row[t-1]) if prev else v)
                for n,row in rows.items() for t,v in enumerate(row)}
        req = constraints(rows,keys)
        domain,small,minimum,counts,eligible = small_classes(keys,req)
        upper0 = int(sum(Fraction(1,s) for s in minimum.values()))
        upper,decisions = packing(domain,small,upper0)
        witness = construct(rows,keys,domain,small,eligible)
        print(name,counts,upper0,upper,decisions,len(witness["groups"]),flush=True)
        results[name] = dict(counts=counts,minimum=minimum,reciprocal=upper0,upper=upper,
                             decisions=decisions,witness=witness)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
