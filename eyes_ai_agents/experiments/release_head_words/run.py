from collections import defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/caboose_flanks/continuation.json",
         "experiments/release_head_words/PLAN.md","experiments/release_head_words/run.py"]


def compile_heads(rows,groups,width,active_count,timeout):
    bits = (width-1).bit_length()
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=timeout*1000)
    canonical = {}
    children = defaultdict(set)
    used = {}
    parent = {}
    def root(c):
        while parent[c]!=c:
            c = parent[c]
        return c
    for n,row in rows.items():
        prefix = ()
        for t,v in enumerate(row):
            child = prefix+(v,)
            name = canonical.setdefault(child,(n,t))
            parent.setdefault(name,name)
            used[n,t] = name
            children[prefix].add(name)
            prefix = child
    for g in groups:
        a = used[tuple(g[0])]
        for c in g[1:]:
            parent[root(used[tuple(c)])] = root(a)
    labels = {c:root(v) for c,v in used.items()}
    variables = {c:z3.BitVec(f"r{i}",bits) for i,c in enumerate(sorted(set(labels.values())))}
    head = {c:variables[v] for c,v in labels.items()}
    active = [z3.Bool(f"a{v}") for v in range(width)]
    solver.add(z3.AtMost(*active,active_count),z3.AtLeast(*active,active_count))
    for c in children.values():
        if len(c)>1:
            solver.add(z3.Distinct(*(head[t] for t in sorted(c))))
    for n,row in rows.items():
        last = {}
        for t,v in enumerate(row):
            earlier = last.get(v)
            candidates = sorted({labels[n,j] for j in range(0 if earlier is None else earlier+1,t)})
            expected = head[n,t]
            released = z3.Or(*(expected==variables[c] for c in candidates))
            if earlier is None:
                solver.add(z3.If(active[v],expected==v,released))
            else:
                solver.add(released)
            last[v] = t
    start = time.monotonic()
    status = solver.check()
    report = dict(status=str(status),seconds=time.monotonic()-start,
                  vars=len(variables),constraints=len(solver.assertions()))
    if status==z3.unknown:
        report["reason"] = solver.reason_unknown()
    if status==z3.sat:
        m = solver.model()
        slots = [v for v,a in enumerate(active) if z3.is_true(m.eval(a,model_completion=True))]
        paths = {n:[m.eval(head[n,t],model_completion=True).as_long() for t in range(len(row))]
                 for n,row in rows.items()}
        report.update(active=slots,paths=paths,replay=physical(rows,paths,set(slots),width))
    return report


def physical(rows,paths,active,width):
    routes = {}
    for n,row in rows.items():
        word = paths[n]
        assert set(word)<=active
        future = {}
        incoming = []
        for h,v in reversed(list(zip(word,row,strict=True))):
            incoming.append(future.get(h))
            future[h] = v
        deck = list(range(width))
        out = []
        for t,(v,h,load) in enumerate(zip(row,word,reversed(incoming),strict=True)):
            if deck[h]!=v:
                return dict(status="failure",cell=[n,t],expected=v,actual=deck[h])
            hidden = set(range(width))-active
            if load is None:
                free = hidden-{deck.index(w) for w in row[t+1:]}
                if not free:
                    return dict(status="no_unused_card",cell=[n,t])
                dest = min(free)
            else:
                dest = deck.index(load)
                if dest not in hidden:
                    return dict(status="active_load",cell=[n,t])
            deck[h],deck[dest] = deck[dest],deck[h]
            out.append(dest)
        routes[n] = out
    by_prefix,by_pair = defaultdict(set),defaultdict(set)
    for n,row in rows.items():
        prefix = ()
        for t,v in enumerate(row):
            prefix += (v,)
            by_prefix[prefix].add(routes[n][t])
            by_pair[(row[t-1] if t else -1,v)].add(routes[n][t])
    return dict(status="replay",routes=routes,
                prefix_conflicts=sum(len(x)>1 for x in by_prefix.values()),
                pair_conflicts=sum(len(x)>1 for x in by_pair.values()))


def main():
    pos = compile_heads({"A":[0,1,2,0,1,3]},[],4,2,5)
    assert pos["status"]=="sat"
    assert physical({"A":[0,1,2,0,1,3]},{"A":[0,0,0,0,0,3]},{0,3},4)["status"]=="replay"
    neg = compile_heads({"A":[0],"B":[1]},[[("A",0),("B",0)]],4,2,5)
    assert neg["status"]=="unsat"
    corpus,policy,source = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    assert 12 in [c["boundary"] for c in source["cases"]]
    choices = {"full139":next(p["groups"] for p in policy["policies"] if p["name"]=="full139"),
               "caboose":[[(n,t+k-1+2*(n=="W1" and k>=12)) for n,t in
                            (("E2",45),("E2",80),("W1",40),("W1",70))] for k in range(24)]}
    results = {}
    for name,groups in choices.items():
        r = compile_heads(rows,groups,83,37,30)
        print(name,r["status"],r["seconds"],r.get("replay",{}).get("status"),
              r.get("replay",{}).get("pair_conflicts"),flush=True)
        results[name] = dict(groups=groups,**r)
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,controls=[pos,neg],results=results))+"\n")


if __name__=="__main__":
    main()
