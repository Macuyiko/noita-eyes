from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.visible_hidden_routes.run import constraints,closure

FILES = ["data/corpus.json","experiments/visible_hidden_routes/run.py",
         "experiments/pair_route_equal_heads/origins.json",
         "experiments/three_field_routes/PLAN.md","experiments/three_field_routes/run.py"]


def digits(v):
    return v//25,v//5%5,v%5


def main():
    corpus,origins = [json.loads((ROOT/p).read_bytes()) for p in (FILES[0],FILES[2])]
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    target = origins["results"]["full139"]["minimum"]["value"]
    features = {(n,t):((-1,-1,-1) if t==0 else digits(row[t-1]))+digits(v)+(t%2,)
                for n,row in rows.items() for t,v in enumerate(row)}
    results = []
    for fields in combinations(range(7),3):
        keys = {c:tuple(f[i] for i in fields) for c,f in features.items()}
        req = constraints(rows,keys)
        rep,merges = closure(keys,req)
        classes = sorted(set(rep.values()))
        index = {v:i for i,v in enumerate(classes)}
        feature = {c:index[rep[k]] for c,k in keys.items()}
        need = defaultdict(set)
        for a,b in req:
            i = index[rep[a]]
            options = {index[rep[v]] for v in b}
            if i not in options:
                need[i].add(sum(1<<v for v in options))
        deadline = defaultdict(set)
        for n,row in rows.items():
            prefix = 0
            seen = set()
            for t,v in enumerate(row):
                if v not in seen:
                    deadline[v].add(prefix)
                    seen.add(v)
                prefix |= 1<<feature[n,t]
        releases = [r for r in deadline.values() if 0 not in r]
        counts = []
        minimum = [4]*len(classes)
        for k in range(1,4):
            count = 0
            for group in combinations(range(len(classes)),k):
                mask = sum(1<<v for v in group)
                if any(not mask&option for v in group for option in need[v]):
                    continue
                if not any(all(mask&prefix for prefix in r) for r in releases):
                    continue
                count += 1
                for v in group:
                    minimum[v] = min(minimum[v],k)
            counts.append(count)
        bound = int(sum(Fraction(1,k) for k in minimum))
        results.append(dict(fields=fields,keys=len(set(keys.values())),classes=classes,merges=merges,
                            counts=counts,minimum=minimum,upper=bound))
        print(fields,len(classes),counts,bound,flush=True)
    print("maximum",max(c["upper"] for c in results),"required",target)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,target=target,results=results))+"\n")


if __name__=="__main__":
    main()
