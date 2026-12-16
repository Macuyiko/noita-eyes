import ast,json
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
runner = here/"run.py"
nodes = []
for item in ast.parse(runner.read_bytes()).body:
    if isinstance(item,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="raw" for x in item.targets):
        break
    nodes.append(item)
scope = {"__file__":str(runner)}
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(runner),"exec"),scope)
prior = here/"result.json"
saved = json.loads(prior.read_bytes())
assert saved["control"]["status"]=="SAT"
raw = json.loads(source.read_bytes())["full"]
fit = scope["solve"]([r[1:19] for r in raw.values()])
if "key" in fit:
    fit["frozen_matches"] = {name:len(scope["joined"].physical(r[1:],fit["key"],set(fit["active"])))
                             for name,r in raw.items()}
    print(fit["frozen_matches"],flush=True)
files = (source,runner,prior,here/"PREFIX_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in files}
(here/"prefix.json").write_text(json.dumps(dict(result=fit,hashes=hashes),indent=2)+"\n")
