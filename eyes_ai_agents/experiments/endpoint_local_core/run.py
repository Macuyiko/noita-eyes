import ast
from hashlib import sha256
import json
from pathlib import Path

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
relations = root/"experiments/marker_policy_dependence/result.json"
check_source = root/"experiments/endpoint_tie_sensitivity/hard.py"
rows = json.loads(source.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
windows = json.loads(relations.read_bytes())["maximal"]
node = next(x for x in ast.parse(check_source.read_bytes()).body
            if isinstance(x,ast.FunctionDef) and x.name=="check")
namespace = {"cp_model":cp_model}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(check_source),"exec"),namespace)
check = namespace["check"]
families = {}
for i in (0,3):
    a,p,b,q,n = windows[i]
    families[f"registered_{i}"] = [((a,p+d),(b,q+d)) for d in range(1,n)]
families["caboose_e2"] = [(("E2",45+d),("E2",80+d)) for d in range(1,24)]
families["caboose_w1"] = [(("W1",40+d+2*(d>=11)),("W1",70+d+2*(d>=11)))
                         for d in range(1,24)]
results = {}
for name,pairs in families.items():
    assert check(rows,1,pairs)=="INFEASIBLE"
    core = list(pairs)
    for pair in pairs:
        smaller = [x for x in core if x!=pair]
        if check(rows,1,smaller)=="INFEASIBLE":
            core = smaller
    trials = [check(rows,1,[x for x in core if x!=pair]) for pair in core]
    results[name] = dict(core=core,deletion_status=trials)
    print(name,core,trials,flush=True)
paths = (source,relations,check_source,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
