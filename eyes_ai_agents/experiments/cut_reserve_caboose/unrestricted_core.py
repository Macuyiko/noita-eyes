from hashlib import sha256
import json
from pathlib import Path

from unrestricted_bridge import HERE,ROOT,solve

source = ROOT/"data/corpus.json"
prior = HERE/"unrestricted_bridge_result.json"
raw = json.loads(source.read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
inventory = json.loads((HERE/"dense_propagated_result.json").read_bytes())["results"]
seeds = sorted({tuple(b&((1<<n)-1) for b,n in zip(w["bits"],(57,60)))
                for case in inventory.values() for w in case["case"]["wins"]})
assert len(seeds)==12
checks = {}


def test(offsets):
    name = ",".join(map(str,offsets))
    if name not in checks:
        tried = {}
        status = "UNSAT"
        for seed in seeds:
            case = solve(rows,seed,offsets=offsets)
            tried[str(seed)] = case
            if "bridge" in case:
                status = "SAT"
                break
            if case["status"]=="UNKNOWN":
                status = "UNKNOWN"
        checks[name] = dict(status=status,tried=tried)
        print(offsets,status,flush=True)
    return checks[name]["status"]


core = list(range(7))
assert test([])=="SAT"
for d in range(7):
    reduced = [n for n in core if n!=d]
    if test(reduced)=="UNSAT":
        core = reduced
assert test(core)=="UNSAT"
assert all(test([i for i in core if i!=d])=="SAT" for d in core)
print("Core",core,flush=True)
paths = (source,prior,HERE/"unrestricted_bridge.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"unrestricted_core_result.json").write_text(json.dumps(dict(core=core,checks=checks,
                                                                hashes=hashes),indent=2)+"\n")
