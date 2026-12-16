import ast
from collections import deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from run import HERE,ROOT,PREVIOUS,search

saved = json.loads((HERE/"result.json").read_bytes())
start,end = saved["local"]["window"]
panel = saved["local"]["panel"]
source = ROOT/"data/corpus.json"
row = json.loads(source.read_bytes())["full"][panel][start:end]
defs = [x for x in ast.parse(PREVIOUS.read_bytes()).body
        if isinstance(x,ast.FunctionDef) and x.name in ("canon","inverse","graph")]
scope = {"deque":deque,"combinations":combinations}
exec(compile(ast.Module(body=defs,type_ignores=[]),str(PREVIOUS),"exec"),scope)
right = [(0,)]+sorted(scope["graph"](83,2,38)[0])
cases = [dict(active=a,**search([row],a)) for a in right]
paths = (source,PREVIOUS,HERE/"run.py",HERE/"result.json",HERE/"SMALL_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"small.json").write_text(json.dumps(dict(cases=cases,hashes=hashes),indent=2)+"\n")
print({s:sum(x["status"]==s for x in cases) for s in ("UNSAT","SAT","UNKNOWN")})
