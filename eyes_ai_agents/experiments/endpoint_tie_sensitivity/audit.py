from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import z3

here = Path(__file__).resolve().parent
root = here.parents[1]
corpus = json.loads((root/"data/corpus.json").read_bytes())["full"]
windows = json.loads((root/"experiments/marker_policy_dependence/result.json").read_bytes())["maximal"]
saved = json.loads((here/"result.json").read_bytes())
for name,digest in saved["hashes"].items():
    assert sha256((root/name).read_bytes()).hexdigest()==digest


def constraints(start,gap,family):
    result = []
    if family in ("registered","joint"):
        for idx,(a,p,b,q,n) in enumerate(windows):
            if idx in (1,2):
                continue
            result.extend(((a,p+k),(b,q+k)) for k in range(1,n))
    if family in ("caboose","joint"):
        for k in range(1,24):
            z = k+2 if k>=gap else k
            result.append((("E2",45+k),("E2",80+k),("W1",40+z),("W1",70+z)))
    return result


def entries(start):
    for name,row in corpus.items():
        for t in range(start,len(row)):
            last = next((i for i in range(t-1,start-1,-1) if row[i]==row[t]),None)
            if last is None:
                continue
            unseen = set()
            final = []
            for i in range(t-1,last,-1):
                if row[i] not in unseen:
                    unseen.add(row[i])
                    final.append((name,i))
            yield (name,t),(name,last),final


def audit_case(start,gap,family,result):
    groups = constraints(start,gap,family)
    assert len(groups)==result["groups"]
    if "removed" not in result:
        return None
    bits = {(name,t+start):v for name,seq in result["end"].items() for t,v in enumerate(seq)}
    known = {}
    for cell,anchor,final in entries(start):
        known[cell] = (82 if bits[anchor] else len(final))-sum(bits[x] for x in final)
    assert all(1<=r<=81 for r in known.values())
    rejected = []
    for i,group in enumerate(groups):
        if len({bits[x] for x in group})>1 or len({known[x] for x in group if x in known})>1:
            rejected.append(i)
    assert set(rejected)<=set(result["removed"])
    if result["status"]=="OPTIMAL":
        assert rejected==result["removed"]
    bound = result["removal_lower_bound"]
    if bound==0:
        return "zero-bound"
    solver = z3.Solver()
    solver.set(timeout=8000)
    chosen = {}
    def side(cell):
        if cell not in chosen:
            chosen[cell] = z3.Bool(str(cell))
        return chosen[cell]
    rank = {}
    for cell,anchor,final in entries(start):
        toward_front = sum(z3.If(side(x),0,1) for x in final)
        toward_back = len(final)-toward_front
        q = rank[cell] = z3.If(side(anchor),82-toward_back,toward_front)
        solver.add(q>=1,q<=81)
    fail = []
    for group in groups:
        side_match = [side(x)==side(group[0]) for x in group[1:]]
        occupied = [rank[x] for x in group if x in rank]
        rank_match = [r==occupied[0] for r in occupied[1:]]
        fail.append(z3.Not(z3.And(*(side_match+rank_match))))
    solver.add(z3.PbLe([(f,1) for f in fail],bound-1))
    status = solver.check()
    assert status!=z3.sat
    return str(status)


output = {}
for key,result in saved["results"].items():
    start,gap,family = key.split("_")
    output[key] = audit_case(int(start),int(gap),family,result)
    print(key,output[key],flush=True)
(here/"audit.json").write_text(json.dumps(output,indent=2)+"\n")
