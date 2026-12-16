import ast,json
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
path = here/"run.py"
previous = here/"result.json"
namespace = {"__file__":str(path)}
body = []
for node in ast.parse(path.read_bytes()).body:
    if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="rows" for x in node.targets):
        break
    body.append(node)
exec(compile(ast.Module(body=body,type_ignores=[]),str(path),"exec"),namespace)
rows = json.loads(source.read_bytes())["full"]
body = rows["W1"][1:]
count = json.loads(previous.read_bytes())["results"]["full"]["depth"]
assert count==82
result = namespace["solve"](body[-count:],body[:-count])
files = (source,path,previous,here/"LONG_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in files}
(here/"long.json").write_text(json.dumps(dict(result=result,length=count,hashes=hashes),indent=2)+"\n")
