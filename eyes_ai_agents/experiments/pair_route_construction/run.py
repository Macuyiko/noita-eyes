from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.visible_hidden_routes.run import constraints,closure,replay

FILES = ["data/corpus.json","experiments/pair_route_recovery/result.json",
         "experiments/pair_route_construction/PLAN.md","experiments/pair_route_construction/run.py",
         "experiments/visible_hidden_routes/run.py"]


def setbits(mask):
    while mask:
        bit = mask&-mask
        yield bit
        mask ^= bit


def problem(rows):
    features = {(n,t):(row[t-1] if t else -1,v) for n,row in rows.items() for t,v in enumerate(row)}
    req = constraints(rows,features)
    normalized,_ = closure(features,req)
    number = {k:i for i,k in enumerate(sorted(set(normalized.values())))}
    keys = {k:1<<number[v] for k,v in normalized.items()}
    returns = defaultdict(set)
    for source,options in req:
        a = keys[source]
        mask = 0
        for x in options:
            mask |= keys[x]
        if not a&mask:
            returns[a].add(mask)
    first = defaultdict(set)
    for n,row in rows.items():
        seen = set()
        prior = 0
        for t,v in enumerate(row):
            if v not in seen:
                first[v].add(prior)
                seen.add(v)
            prior |= keys[features[n,t]]
    def essential(masks):
        return sorted(m for m in masks if not any(m!=q and m&q==q for q in masks))
    return features,keys,{v:essential(s) for v,s in returns.items()},{v:essential(s) for v,s in first.items()}


def construct(rows,width,threshold,restarts,seed):
    features,keys,returns,initial = problem(rows)
    full = 0
    for b in keys.values():
        full |= b
    assert set(initial)==set(range(width))
    candidates = [v for v in initial if all(initial[v])]
    rng = random.Random(seed)
    best = None
    attempts = 0
    popularity = defaultdict(int)
    for masks in returns.values():
        for m in masks:
            if m.bit_count()<=3:
                for b in setbits(m):
                    popularity[b] += 1

    def valid_default(mask,v):
        return all(mask&q for q in initial[v]) and all(
            all(mask&q for q in need) for b,need in returns.items() if b&mask)

    def split(mask,card,default):
        chosen = 0
        unsatisfied = initial[card][:]
        for _ in range(24):
            if not unsatisfied:
                return chosen if valid_default(mask^chosen,default) else 0
            smallest = min(unsatisfied,key=lambda m:(m&mask).bit_count())&mask
            if not smallest:
                return 0
            ranked = sorted(setbits(smallest),key=lambda b:(
                len(returns.get(b,())) + popularity[b] - 2*sum(bool(b&m) for m in unsatisfied),
                rng.random()))
            bit = rng.choice(ranked[:min(6,len(ranked))])
            chosen |= bit
            unsatisfied = [m for m in unsatisfied+list(returns.get(bit,())) if not m&chosen]
        return chosen if not unsatisfied and valid_default(mask^chosen,default) else 0

    history = []
    for trial in range(restarts):
        default = rng.choice(candidates)
        remaining = full
        order = [v for v in candidates if v!=default]
        rng.shuffle(order)
        if trial%2==0:
            order.sort(key=lambda v:min(m.bit_count() for m in initial[v]))
        classes = []
        for card in order:
            for _ in range(3):
                attempts += 1
                choice = split(remaining,card,default)
                if choice:
                    remaining ^= choice
                    classes.append((choice,card))
                    break
        classes.append((remaining,default))
        history.append(len(classes))
        if best is None or len(classes)>len(best):
            best = classes
            print("best",trial,len(best),flush=True)
        if len(best)>=threshold:
            break
    owners = {b:v for mask,v in best for b in setbits(mask)}
    lookup = {k:owners[b] for k,b in keys.items()}
    routes = {c:lookup[k] for c,k in features.items()}
    assert not constraints(rows,routes)
    hidden = {v:v for v in set(lookup.values())}
    paths = replay(rows,routes,hidden,width)
    return dict(history=history,attempts=attempts,lookup=[[a,b,v] for (a,b),v in sorted(lookup.items())],
                paths=paths,hidden=sorted(hidden))


def main():
    toy = construct({"a":[0,1,2,0,1,3]},4,2,16,480000)
    assert len(toy["hidden"])==2
    corpus = json.loads((ROOT/FILES[0]).read_bytes())
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    result = construct(rows,83,46,64,480001)
    print("target",len(result["hidden"]),result["attempts"],flush=True)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,toy=toy,target=result),indent=2)+"\n")


if __name__=="__main__":
    main()
