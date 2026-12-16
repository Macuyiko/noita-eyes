from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/eye_selected_swap/rank.json","experiments/eye_swap_physical/PLAN.md",
         "experiments/eye_swap_physical/run.py"]


def fit(rows, groups, width, trigger, seconds, rank=0):
    bits = (width-1).bit_length()
    zero = z3.BitVecVal(0,bits)
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=seconds*1000)
    endpoints = {}
    prefix = {}
    contexts = []
    reads = {}
    for n,row in rows.items():
        p = phase = 0
        for t,v in enumerate(row):
            reads[n,t] = (p,phase,v)
            context = phase,v
            key = p,context
            if key not in prefix:
                prefix[key] = len(contexts)+1
                contexts.append(key)
            p = prefix[key]
            phase ^= v==trigger
            if context not in endpoints:
                a,b = z3.BitVecs(f"a{context[0]}_{v} b{context[0]}_{v}",bits)
                endpoints[context] = (a,b)
                solver.add(z3.ULE(a,b),z3.ULE(b,width-1),z3.Implies(a==b,a==zero))
    cached = {}
    def position(p,v):
        if p==0:
            return z3.BitVecVal(v,bits)
        if (p,v) not in cached:
            previous,context = contexts[p-1]
            before = position(previous,v)
            a,b = endpoints[context]
            x = z3.BitVec(f"x{p}_{v}",bits)
            solver.add(x==z3.If(before==a,b,z3.If(before==b,a,before)))
            cached[p,v] = x
        return cached[p,v]
    paired = []
    for group in groups:
        heads = {}
        for n,t in group:
            node,q,v = reads[n,t]
            pos = position(node,v)
            if q in heads:
                solver.add(heads[q]==pos)
            else:
                heads[q] = pos
        if len(heads)==2:
            paired.append((heads[0],heads[1]))
    for (a,b),(c,d) in itertools.combinations(paired,2):
        solver.add((a==c)==(b==d))
    if rank:
        keys = []
        novel = []
        for q,v in sorted(endpoints):
            if q:
                continue
            a,b = endpoints[q,v]
            code = z3.Concat(a,b)
            novel.append(z3.And(a!=b,*(code!=old for old in keys)))
            keys.append(code)
        assert len(keys)>=rank
        # Count the first appearance of each nonidentity unordered pair.
        solver.add(z3.AtLeast(*novel,rank))
    print("compiled",width,len(contexts),len(cached),len(solver.assertions()),flush=True)
    started = time.monotonic()
    status = solver.check()
    result = dict(status=str(status),seconds=time.monotonic()-started,
                  assertions=len(solver.assertions()),positions=len(cached),prefixes=len(contexts))
    if status==z3.unknown:
        result["reason"] = solver.reason_unknown()
    if status==z3.sat:
        model = solver.model()
        key = {context:tuple(model.eval(x,model_completion=True).as_long() for x in pair)
               for context,pair in endpoints.items()}
        result["key"] = [[q,v,*pair] for (q,v),pair in sorted(key.items())]
        result["replay"] = replay(rows,groups,width,trigger,key,rank)
    return result


def replay(rows, groups, width, trigger, key, rank):
    assert sum(a!=b for a,b in {pair for (q,_),pair in key.items() if q==0})>=rank
    slots = {}
    for n,row in rows.items():
        deck = list(range(width))
        q = 0
        for t,v in enumerate(row):
            slots[n,t] = q,deck.index(v)
            a,b = key[q,v]
            deck[a],deck[b] = deck[b],deck[a]
            q ^= v==trigger
    bijection = {}
    for g in groups:
        heads = {}
        for cell in g:
            q,v = slots[tuple(cell)]
            assert heads.setdefault(q,v)==v
        if len(heads)==2:
            assert bijection.setdefault(heads[0],heads[1])==heads[1]
    assert len(set(bijection.values()))==len(bijection)
    missing = sorted(set(range(width))-set(bijection))
    available = sorted(set(range(width))-set(bijection.values()))
    bijection.update(zip(missing,available,strict=True))
    inverse = {v:k for k,v in bijection.items()}
    decoded = {cell:slot if q==0 else inverse[slot] for cell,(q,slot) in slots.items()}
    assert all(len({decoded[tuple(c)] for c in g})==1 for g in groups)
    for n,row in rows.items():
        deck = list(range(width))
        q = 0
        for t,v in enumerate(row):
            symbol = decoded[n,t]
            emitted = deck[bijection[symbol] if q else symbol]
            assert emitted==v
            a,b = key[q,emitted]
            deck[a],deck[b] = deck[b],deck[a]
            q ^= emitted==trigger
    return [bijection[i] for i in range(width)]


def planted():
    rng = random.Random(463001)
    width = 6
    trigger = 4
    secret = {pair:tuple(sorted(rng.sample(range(width),2)))
              for pair in itertools.product(range(2),range(width))}
    rows = {}
    groups = defaultdict(list)
    correspondence = [2,0,4,1,5,3]
    for n in ("a","b","c"):
        row = []
        q = 0
        deck = list(range(width))
        for t in range(18):
            x = rng.randrange(width)
            groups[x].append((n,t))
            v = deck[correspondence[x] if q else x]
            row.append(v)
            a,b = secret[q,v]
            deck[a],deck[b] = deck[b],deck[a]
            q ^= v==trigger
        rows[n] = row
    result = fit(rows,list(groups.values()),width,trigger,10)
    assert result["status"]=="sat"
    negative = fit({"a":[0],"b":[1]},[[("a",0),("b",0)]],width,trigger,10)
    assert negative["status"]=="unsat"
    return result,negative


def main():
    controls = planted()
    corpus,policy,rank = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    groups = next(p["groups"] for p in policy["policies"] if p["name"]=="full139")
    bound = len(rank["cases"]["full139"]["forest"])
    result = fit(rows,groups,83,27,600,bound)
    print(result["status"],result["seconds"],flush=True)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,controls=controls,
                                                   z3=z3.get_version_string(),result=result))+"\n")


if __name__=="__main__":
    main()
