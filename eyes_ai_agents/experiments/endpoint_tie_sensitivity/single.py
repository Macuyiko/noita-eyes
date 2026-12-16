import ast
from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

from run import HERE,CORPUS,REL,groups

source = HERE/"hard.py"
definition = next(node for node in ast.parse(source.read_bytes()).body
                  if isinstance(node,ast.FunctionDef) and node.name=="check")
scope = {"cp_model":cp_model}
exec(compile(ast.Module(body=[definition],type_ignores=[]),str(source),"exec"),scope)
rows = json.loads(CORPUS.read_bytes())["full"]
windows = json.loads(REL.read_bytes())["maximal"]
events = groups(windows,11,"joint")
results = [scope["check"](rows,1,[group]) for group in events]
bad = [{"index":i,"group":events[i]} for i,s in enumerate(results) if s=="INFEASIBLE"]
paths = (CORPUS,REL,source,HERE/"HARD_PLAN.md",Path(__file__))
hashes = {str(p):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"single.json").write_text(json.dumps(dict(results=results,bad=bad,hashes=hashes),indent=2)+"\n")
print("single infeasible",len(bad),bad[:8],flush=True)
