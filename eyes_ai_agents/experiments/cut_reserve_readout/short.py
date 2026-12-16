from hashlib import sha256
import json
from pathlib import Path

from support import HERE, ROOT, K, SHIFT, heads, plant, routes, solve

width = 26
source = ROOT/"data/corpus.json"
comparison = ROOT/"experiments/cut_reserve_boolean/result.json"
rows,digest = plant()
fixture = [r[:width] for r in rows]
controls = {}
for name,data in (("original",fixture),("renamed",[[(17*x+5)%83 for x in r] for r in fixture]),
                  ("negative",[[0,0]])):
    case = solve(data,30)
    controls[name] = case
    print(name,case["status"],case["seconds"],case.get("support"),flush=True)
assert controls["negative"]["status"]=="UNSAT"
assert all(controls[n]["status"]!="UNSAT" for n in ("original","renamed"))
target = None
if "key" in controls["original"]:
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    body = {n:r[1:] for n,r in raw.items()}
    target = solve([r[:width] for r in body.values()],30)
    if "key" in target:
        key = target["key"]
        decoded = {n:heads(row,key) for n,row in body.items()}
        assert all(len(v)==routes.arithmetic.replay(body[n],K,SHIFT,key) for n,v in decoded.items())
        distinct = {tuple(body[n][:i]) for n,v in decoded.items()
                    for i in range(width+1,len(v)+1)}
        target["frozen"] = dict(decoded=decoded,distinct=len(distinct),
            total=sum(map(len,decoded.values()))-width*len(body),
            support=len({h for v in decoded.values() for h in v}))
    print("target",target["status"],target["seconds"],target.get("support"),flush=True)
base = json.loads(comparison.read_bytes())["cases"]["39,39"]["frozen"]
paths = (source,comparison,HERE/"support.py",HERE/"SHORT_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"short_result.json").write_text(json.dumps(dict(controls=controls,
    target=target,baseline=base,plant_hash=digest,hashes=hashes),indent=2)+"\n")
