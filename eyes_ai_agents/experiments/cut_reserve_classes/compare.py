from hashlib import sha256
import json
from pathlib import Path

from joint import HERE, ROOT, solve

source = ROOT/"data/corpus.json"
checked = HERE/"joint_result.json"
rows = [row[1:27] for row in json.loads(source.read_bytes())["full"].values()]
restricted = json.loads(checked.read_bytes())["results"]
results = {}
for params,case in restricted.items():
    assert case["status"]=="INFEASIBLE"
    k,shift = map(int,params.split(","))
    result = solve(rows,k,shift,list(range(1<<k)))
    assert result["status"] in ("INFEASIBLE","UNKNOWN")
    results[params] = result
    print(params,result["status"],result["seconds"],flush=True)
paths = (source,checked,HERE/"joint.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"comparison.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                indent=2)+"\n")
