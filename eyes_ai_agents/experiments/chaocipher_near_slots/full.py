import ast,json
from hashlib import sha256
from pathlib import Path
from random import Random

import numpy as np
from numba import njit
from compiled import encode

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
base = here/"compiled.py"
# Reuse the iterative choice and undo loop. Only deck-state indexing
# changes from chronological depth to explicit parent and child nodes.
tree_def = next(x for x in ast.parse((root/"experiments/chaocipher_slot38_replay/run.py").read_bytes()).body
                if isinstance(x,ast.FunctionDef) and x.name=="tree")
scope = {"np":np,"njit":njit}
exec(compile(ast.Module(body=[tree_def],type_ignores=[]),"<trie>", "exec"),scope)
tree = scope["tree"]
search_code = ast.unparse(next(x for x in ast.parse(base.read_bytes()).body
                               if isinstance(x,ast.FunctionDef) and x.name=="search"))
search_code = search_code.replace("def search(raw, right, slot, cap):",
                                  "def search(raw, right, slot, cap, parents):")
search_code = search_code.replace("r = active[depth, next_choice[depth]]",
                                  "parent = parents[depth]\n        r = active[parent, next_choice[depth]]")
search_code = search_code.replace("left[depth, r]","left[parent, r]")
search_code = search_code.replace("left[depth, (j + r) % 83]","left[parent, (j + r) % 83]")
search_code = search_code.replace("active[depth, i]","active[parent, i]")
assert "left[depth," not in search_code and "active[depth," not in search_code
exec(compile(search_code,"<trie-search>","exec"),scope)
search = scope["search"]


def solve(rows,active,slot,cap):
    edges = tree(rows)
    assert all(child==i+1 for i,(_,child,_) in enumerate(edges))
    parents = np.array([p for p,_,_ in edges])
    values = np.array([v for _,_,v in edges])
    st,nodes,depth,key = search(values,np.array(active),slot,cap,parents)
    result = dict(status=("UNSAT","SAT","UNKNOWN")[st],nodes=nodes,depth=depth)
    if st==1:
        initial = key.tolist()
        unused = iter(sorted(set(range(83))-set(initial)))
        key = [next(unused) if v==-1 else v for v in initial]
        for panel in rows:
            left = key.copy()
            right = [i in active for i in range(83)]
            for eye in panel:
                r = left.index(eye)
                assert right[r]
                left = left[r:]+left[:r]
                left.insert(41,left.pop(1))
                right = right[r+1:]+right[:r+1]
                right.insert(slot,right.pop(2))
        result["left"] = key
    return result


panels = json.loads(source.read_bytes())["full"]
rows = [r[1:] for r in panels.values()]
first = json.loads((here/"result.json").read_bytes())["results"]
known = next(x["right"] for x in first["37"]["cases"] if len(x["right"])==4)
plant = encode(list(range(83)),known,37,24)
assert solve([plant[:18],plant],known,37,1000000)["status"]=="SAT"
verified = next(x for x in first["37"]["cases"] if x.get("shared",{}).get("status")=="UNSAT")
check = solve(rows,verified["right"],37,250000)
assert check["nodes"]==verified["shared"]["nodes"] and check["status"]=="UNSAT"
output = {}
for s,item in first.items():
    outcomes = []
    for case in item["cases"]:
        if case.get("shared",case["prefix"])["status"]!="UNKNOWN":
            continue
        active = case["right"]
        row = solve(rows,active,int(s),30000000)
        outcomes.append(dict(right=active,**row))
    output[s] = outcomes
    print(s,[(x["status"],x["nodes"],x["depth"]) for x in outcomes],flush=True)
paths = (source,base,here/"result.json",here/"COMPILED_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"full.json").write_text(json.dumps(dict(results=output,hashes=hashes),indent=2)+"\n")
