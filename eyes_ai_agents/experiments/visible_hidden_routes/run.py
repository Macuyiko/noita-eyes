from collections import defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/visible_hidden_routes/PLAN.md",
         "experiments/visible_hidden_routes/run.py"]


def slots(rows,routes,width):
    used = set(routes.values())
    candidates = {d:set(range(width)) for d in used}
    for n,row in rows.items():
        touched = set()
        for t,v in enumerate(row):
            for d in used-touched:
                candidates[d].discard(v)
            touched.add(routes[n,t])
    assigned = {}
    def augment(d,seen):
        for v in sorted(candidates[d]-seen):
            seen.add(v)
            if v not in assigned or augment(assigned[v],seen):
                assigned[v] = d
                return True
        return False
    if not all(augment(d,set()) for d in sorted(used,key=lambda d:(len(candidates[d]),d))):
        return None
    return {d:v for v,d in assigned.items()}


def replay(rows,routes,hidden,width):
    paths = {}
    hubs = set(hidden.values())
    for n,row in rows.items():
        deck = list(range(width))
        path = []
        for t,v in enumerate(row):
            a = deck.index(v)
            assert a not in hubs
            b = hidden[routes[n,t]]
            deck[a],deck[b] = deck[b],deck[a]
            path.append(a)
        paths[n] = path
    return paths


def constraints(rows,keys):
    requirements = set()
    for n,row in rows.items():
        last = {}
        for t,v in enumerate(row):
            if v in last:
                s = last[v]
                a = keys[n,s]
                options = frozenset(keys[n,k] for k in range(s+1,t))
                if a not in options:
                    requirements.add((a,options))
            last[v] = t
    return sorted(requirements,key=lambda x:(x[0],sorted(x[1])))


def closure(keys,requirements):
    parent = {k:k for k in keys.values()}
    def root(x):
        while parent[x]!=x:
            x = parent[x]
        return x
    changes = []
    while True:
        before = len(changes)
        for i,(a,b) in enumerate(requirements):
            u = root(a)
            choices = {root(x) for x in b}
            if len(choices)==1 and u not in choices:
                v, = choices
                parent[u] = v
                changes.append([i,u,v])
        if len(changes)==before:
            break
    return {k:root(k) for k in parent},changes


def main():
    toy = {"a":[0,1,2,0,1,3]}
    toy_routes = {("a",t):t%2 for t in range(6)}
    req = constraints(toy,toy_routes)
    assert req==[]
    toy_hubs = slots(toy,toy_routes,4)
    assert toy_hubs is not None and replay(toy,toy_routes,toy_hubs,4)
    assert constraints({"a":[0,1,0]},{("a",0):0,("a",1):1,("a",2):1})==[(0,frozenset({1}))]
    corpus = json.loads((ROOT/FILES[0]).read_bytes())
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027 and set().union(*map(set,rows.values()))==set(range(83))
    def digits(v):
        return (v//25,v//5%5,v%5)
    contexts = {(n,t):((-1,-1,-1) if t==0 else digits(row[t-1]))+digits(v)+(t%2,)
                for n,row in rows.items() for t,v in enumerate(row)}
    result = []
    for mask in range(128):
        keys = {c:tuple(v for i,v in enumerate(data) if mask>>i&1) for c,data in contexts.items()}
        req = constraints(rows,keys)
        mapping,changes = closure(keys,req)
        count = len(set(mapping.values()))
        required = sum(mapping[a] not in {mapping[x] for x in b} for a,b in req)
        case = dict(mask=mask,keys=len(mapping),upper=count,unsatisfied=required,changes=changes)
        if required==0 and count<83:
            routes = {c:mapping[k] for c,k in keys.items()}
            hidden = slots(rows,routes,83)
            if hidden is not None:
                path = replay(rows,routes,hidden,83)
                case.update(hidden=[[r,v] for r,v in sorted(hidden.items())],paths=path)
        result.append(case)
    print("upper",[(k,max(r["upper"] for r in result if r["mask"].bit_count()==k)) for k in range(8)])
    print("best",sorted(((r["upper"],r["mask"]) for r in result if "hidden" in r),reverse=True)[:15])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=result))+"\n")


if __name__=="__main__":
    main()
