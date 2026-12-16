from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.release_head_words.run import physical

files = ["data/corpus.json","experiments/release_head_words/result.json",
         "experiments/pair_route_equal_heads/origins.json","experiments/release_head_words/run.py",
         "experiments/release_head_words/FIXED_PLAN.md","experiments/release_head_words/fixed.py"]
corpus,prior,origins = [json.loads((ROOT/p).read_bytes()) for p in files[:3]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027


def fit(rows,groups,active):
    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=20000)
    heads = {cell:z3.BitVec(f"h{i}",7)
             for i,cell in enumerate((n,t) for n,row in rows.items() for t in range(len(row)))}
    assert len(active)==37
    prefix = defaultdict(dict)
    for n,row in rows.items():
        last = {}
        for t,v in enumerate(row):
            x = heads[n,t]
            earlier = last.get(v)
            if earlier is None and v in active:
                solver.add(x==v)
            else:
                solver.add(z3.Or(*(x==heads[n,j] for j in range(0 if earlier is None else earlier+1,t))))
            previous = tuple(row[:t])
            peer = prefix[previous].setdefault(v,x)
            if not z3.eq(peer,x):
                solver.add(peer==x)
            last[v] = t
    for children in prefix.values():
        if len(children)>1:
            solver.add(z3.Distinct(*children.values()))
    for g in groups:
        solver.add(*(heads[tuple(g[0])]==heads[tuple(c)] for c in g[1:]))
    start = time.monotonic()
    status = solver.check()
    r = dict(status=str(status),seconds=time.monotonic()-start,active=sorted(active),groups=groups)
    if status==z3.unknown:
        r["reason"] = solver.reason_unknown()
    if status==z3.sat:
        model = solver.model()
        paths = {n:[model.eval(heads[n,t]).as_long() for t in range(len(row))] for n,row in rows.items()}
        assert all(set(w)<=active for w in paths.values())
        r.update(paths=paths,replay=physical(rows,paths,active,83))
    return r


results = {}
for name,case in prior["results"].items():
    active = set(range(83))-set(origins["results"][name]["repair"]["hidden"])
    r = fit(rows,case["groups"],active)
    print(name,r["status"],r["seconds"],r.get("replay",{}).get("status"),flush=True)
    results[name] = r
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"fixed.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
