import ast
from hashlib import sha256
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here/"full.json").read_bytes())
first = json.loads((here/"result.json").read_bytes())
for payload in (saved,first):
    for file,digest in payload["hashes"].items():
        assert sha256((root/file).read_bytes()).hexdigest()==digest
for slot,item in first["results"].items():
    expected = {tuple(c["right"]) for c in item["cases"]
                if c.get("shared",c["prefix"])["status"]=="UNKNOWN"}
    assert expected=={tuple(c["right"]) for c in saved["results"][slot]}

src = root/"experiments/chaocipher_slot38_replay/run.py"
names = {"tree","search","verify"}
defs = [x for x in ast.parse(src.read_bytes()).body if isinstance(x,ast.FunctionDef) and x.name in names]
scope = {"sys":sys,"BUDGET":30000000}


def change(left,active,index):
    a = list(left[index:]+left[:index])
    a.insert(41,a.pop(1))
    right = [i in active for i in range(83)]
    b = right[index+1:]+right[:index+1]
    b.insert(37,b.pop(2))
    return tuple(a),tuple(i for i,v in enumerate(b) if v)


scope["change"] = change
exec(compile(ast.Module(body=defs,type_ignores=[]),str(src),"exec"),scope)
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
test = saved["results"]["37"][0]
result = scope["search"]([r[1:] for r in rows.values()],tuple(test["right"]))
assert result["status"]==test["status"]=="UNSAT"
assert result["nodes"]==test["nodes"] and result["deepest"]==test["depth"]
print("PASS: literal nearest-slot quadruple and full case coverage")
