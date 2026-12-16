import ast,json
from hashlib import sha256
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

here = Path(__file__).resolve().parent
root = here.parents[1]
prior = here/"run.py"
source = root/"data/corpus.json"
parts = ast.parse(prior.read_bytes()).body
scope = {"__file__":str(prior),"np":np,"njit":njit}
for x in parts:
    if isinstance(x,ast.If) and isinstance(x.test,ast.Compare):
        break
    exec(compile(ast.Module(body=[x],type_ignores=[]),str(prior),"exec"),scope)
code = ast.unparse(next(x for x in parts if isinstance(x,ast.FunctionDef) and x.name=="search"))
code = code.replace("def search(values, backward, parents, cap):",
                    "def search(values, backward, parents, cap, links):")
code = code.replace("if token != -1 or depth == 0:",
                    "if links[depth] >= 0:\n            end = 1\n            r = reads[links[depth]]\n        elif token != -1 or depth == 0:")
code = code.replace("token = deck[parent, (r + d) % 83]",
                    "token = deck[parent, (r + d) % 83]\n        if owners[label] != -1 and owners[label] != token:\n            continue")
assert "r = reads[links[depth]]" in code and "owners[label] != token" in code
exec(compile(code,"<tied-replay>","exec"),scope)
search = scope["search"]
transport,physical = scope["advance"],scope["physical"]


def solve(row,pairs):
    _,cut,order = min(scope["schedules"](row))
    previous = [0,0]
    parents = []
    backward = [t<cut for t in order]
    for i,side in enumerate(backward,1):
        parents.append(previous[side])
        previous[side]=i
    index = {t:i for i,t in enumerate(order)}
    links = [-1]*len(row)
    for a,b in pairs:
        i,j = sorted((index[a],index[b]))
        assert links[j]==-1
        links[j]=i
    st,nodes,depth,reads,labels = search(np.array([row[t] for t in order]),
        np.array(backward),np.array(parents),60000000,np.array(links))
    result = dict(status=("UNSAT","SAT","UNKNOWN")[st],nodes=nodes,depth=depth,
                  order=order,cut=cut,pairs=pairs)
    if st==1:
        actual = dict(zip(order,reads.tolist()))
        expected = [actual[t] for t in range(len(row))]
        remaining = iter(sorted(set(range(83))-set(labels.tolist())))
        initial = [next(remaining) if v==-1 else int(v) for v in labels]
        for t in range(cut-1,-1,-1):
            initial = [initial[i] for i in transport[expected[t]]]
        active = set(expected)
        assert physical(row,initial,active)==expected
        assert all(expected[a]==expected[b] for a,b in pairs)
        result.update(reads=expected,active=sorted(active),key=initial)
    print(result["status"],nodes,depth,flush=True)
    return result


rng = Random(550)
active = [0,5,12,24,37,48,62,73]
inputs = [rng.choice(active) for _ in range(16)]
pairs = [(i,i+8) for i in range(8)]
for a,b in pairs:
    inputs[b]=inputs[a]
deck = list(range(83))
sample = []
for r in inputs:
    sample.append(deck[r])
    inverse = np.argsort(transport[r])
    deck = [deck[i] for i in inverse]
gate = solve(sample,pairs)
assert gate["status"]=="SAT"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
results = {}
for gap in (11,12):
    pairs = [(39+d+2*(d>=gap),69+d+2*(d>=gap)) for d in range(1,24)]
    item = solve(rows["W1"][1:],pairs)
    if item["status"]=="SAT":
        item["other_matches"] = {name:len(physical(r[1:],item["key"],set(item["active"])))
                                 for name,r in rows.items() if name!="W1"}
    results[gap]=item
paths = (source,prior,here/"TIES_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"ties.json").write_text(json.dumps(dict(results=results,hashes=hashes,control=gate),indent=2)+"\n")
