from hashlib import sha256
import ast,json
from pathlib import Path

from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
corpus = root/"data/corpus.json"
rows = json.loads(corpus.read_bytes())["full"]
runner = here/"free.py"
node = next(x for x in ast.parse(runner.read_bytes()).body
            if isinstance(x,ast.FunctionDef) and x.name=="solve")
env = {"cp_model":cp_model}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(runner),"exec"),env)
solve = env["solve"]
output = {}
for name in ("W1","E2"):
    for gap in (11,12):
        if name=="W1":
            starts = [(40+d+2*(d>=gap),70+d+2*(d>=gap)) for d in range(1,24)]
        else:
            starts = [(45+d,80+d) for d in range(1,24)]
        pairs = [((name,a),(name,b)) for a,b in starts]
        local = {name:rows[name]}
        status = solve(local,1,pairs,False)["status"]
        core = pairs.copy()
        if status=="INFEASIBLE":
            for pair in pairs:
                trial = [x for x in core if x!=pair]
                if solve(local,1,trial,False)["status"]=="INFEASIBLE":
                    core = trial
        print(name,gap,status,core,flush=True)
        output[f"{name}_{gap}"] = dict(status=status,core=core)
paths = (corpus,runner,here/"FREE_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"local.json").write_text(json.dumps(dict(results=output,hashes=hashes),indent=2)+"\n")
