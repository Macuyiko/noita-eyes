import ast
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = here/"audit.py"
syntax = ast.parse(source.read_bytes())
names = {"normalize","gaps","cards"}
defs = [node for node in syntax.body if isinstance(node,ast.FunctionDef) and node.name in names]
scope = {"n":83}
exec(compile(ast.Module(body=defs,type_ignores=[]),str(source),"exec"),scope)
normal,gaps,cards = (scope[name] for name in ("normalize","gaps","cards"))
states = set()
for a,b,c in combinations(range(1,83),3):
    states.add(normal((a,b-a,c-b,83-c)))
parents = defaultdict(set)
for state in states:
    deck = cards(state)
    for p,x in enumerate(deck):
        if x:
            rotated = deck[p+1:]+deck[:p+1]
            selected = rotated.pop(2)
            rotated.insert(38,selected)
            parents[gaps(rotated)].add(state)
marked = {state for state in states if 1 in state}
queue = list(marked)
for state in queue:
    added = parents[state]-marked
    marked.update(added)
    queue.extend(added)
assert len(states)==22140 and marked==states
out = dict(total=len(states),safe=0,source_sha256=sha256(source.read_bytes()).hexdigest(),
           code_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
(here/"quad_audit.json").write_text(json.dumps(out,indent=2)+"\n")
print("PASS: all slot-38 four-input occupancies reach adjacency")
