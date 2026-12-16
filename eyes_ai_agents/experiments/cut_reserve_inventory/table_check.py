from hashlib import sha256
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
previous = root/"experiments/cut_reserve_sat/solve.py"
fit = here/"result.json"
sys.path.insert(0,str(previous.parent))
from solve import solve

raw = json.loads(source.read_bytes())["full"]
cases = json.loads(fit.read_bytes())["results"]
result = {}
for params,case in cases.items():
    if case["status"]=="INFEASIBLE":
        k,s = map(int,params.split(","))
        check = solve([row[1:15] for row in raw.values()],k,s)
        assert check["status"] in ("UNKNOWN","INFEASIBLE")
        result[params] = check
        print(params,check["status"],flush=True)
paths = (source,previous,fit,Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"table_check.json").write_text(json.dumps(dict(result=result,hashes=hashes),
                                                indent=2)+"\n")
