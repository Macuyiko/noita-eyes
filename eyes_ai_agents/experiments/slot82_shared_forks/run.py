from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from random import Random

import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
prior = root/"experiments/slot82_bilateral/run.py"
spec = spec_from_file_location("joined",prior)
joined = module_from_spec(spec)
spec.loader.exec_module(joined)


def tree(rows):
    children = [{}]
    labels = [-1]
    for row in rows:
        p=0
        for eye in row:
            if eye not in children[p]:
                children[p][eye]=len(children)
                children.append({})
                labels.append(eye)
            p=children[p][eye]
    ready = [(0,j) for j in children[0].values()]
    order = {0:0}
    observed = set()
    edges = []
    while ready:
        def priority(edge):
            p,j = edge
            relatives = children[j]
            return (labels[j] in observed,sum(eye in observed for eye in relatives),
                    len(relatives),-j)
        parent,node = max(ready,key=priority)
        ready.remove((parent,node))
        edges.append((order[parent],labels[node]))
        observed.add(labels[node])
        order[node]=len(edges)
        ready.extend((node,j) for j in children[node].values())
    return edges


def solve(rows):
    edges = tree(rows)
    reads = np.array([eye for _,eye in edges])
    parents = np.array([p for p,_ in edges])
    backwards = np.zeros(len(edges),dtype=np.bool_)
    status,nodes,depth,trace,labels = joined.search(reads,backwards,parents,30000000)
    out = dict(status=("UNSAT","SAT","UNKNOWN")[status],nodes=nodes,depth=depth,edges=len(edges))
    if status==1:
        active = set(trace.tolist())
        unused = iter(sorted(set(range(83))-set(labels.tolist())))
        key = [next(unused) if x==-1 else int(x) for x in labels]
        codes = [joined.physical(row,key,active) for row in rows]
        assert all(len(c)==len(row) for c,row in zip(codes,rows))
        out.update(key=key,active=sorted(active),codes=codes)
    print(out["status"],nodes,depth,len(edges),flush=True)
    return out


def plant():
    rng = Random(551)
    active = [0,4,9,14,25,38,52,65,77]
    initial = rng.sample(range(83),83)
    common = [rng.choice(active) for _ in range(4)]
    sample = []
    for a in (0,4,9):
        left,right = initial.copy(),list(range(83))
        row = []
        for read in [*common,a,*[rng.choice(active) for _ in range(11)]]:
            p = right.index(read)
            row.append(left[p])
            left = left[p:]+left[:p]
            left.insert(41,left.pop(1))
            right = right[p+1:]+right[:p+1]
            right.append(right.pop(2))
        sample.append(row)
    return sample


raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
control = plant()
gate = solve(control)
assert gate["status"]=="SAT"
cases = [("all_fork",3,list(raw)),("early_triple",25,["E1","W1","E2"]),
         ("middle_pair",6,["W2","W3"]),("late_triple",21,["E4","W4","E5"])]
results = {}
for name,start,names in cases:
    assert len({tuple(raw[n][1:start]) for n in names})==1
    entry = solve([raw[n][start:start+16] for n in names])
    entry.update(start=start,names=names)
    if "key" in entry:
        entry["frozen_matches"] = {n:len(joined.physical(raw[n][start:],entry["key"],
                                                   set(entry["active"]))) for n in names}
    results[name]=entry
results["full"] = solve([row[1:] for row in raw.values()])
paths = (source,prior,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
    control=gate,control_rows=control),indent=2)+"\n")
