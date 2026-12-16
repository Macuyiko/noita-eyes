import ast,json
from collections import deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = here/"run.py"
syntax = ast.parse(source.read_bytes())
names = {"canon","inverse","graph"}
definitions = [x for x in syntax.body if isinstance(x,ast.FunctionDef) and x.name in names]
scope = {"deque":deque,"combinations":combinations}
exec(compile(ast.Module(body=definitions,type_ignores=[]),str(source),"exec"),scope)
results = {}
for slot in range(27,39):
    safe,total,depth = scope["graph"](83,4,slot)
    results[slot] = dict(safe=len(safe),total=total,max_depth=depth,
                         first_safe=min(safe,default=None))
    print(slot,len(safe),total,depth,flush=True)
paths = (source,here/"result.json",here/"QUAD_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"quad.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
