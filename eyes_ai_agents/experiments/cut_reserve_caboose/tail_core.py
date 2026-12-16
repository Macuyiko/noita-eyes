"""Post-result deletion audit at the first impossible E2 eye."""
from hashlib import sha256
import json
from pathlib import Path

import symbolic_tails as engine

here,root = engine.HERE,engine.ROOT
source = root/"data/corpus.json"
prior = here/"tail_boundary_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw["W1"][40:103],raw["E2"][45:111]]
original = engine.ties
results = {}
for name,record in json.loads(prior.read_bytes())["results"].items():
    gap = int(name)
    assert record["bounds"]["full_W1"]=={"last":[63,65],"next":[63,66]}
    seeds = next(c["tried"] for c in record["cases"] if c["lengths"]==[63,66] and c["aligned"])
    assert all(s["status"]=="INFEASIBLE" for s in seeds)
    retained = list(range(24))
    checks = {}

    def test(offsets):
        key = ",".join(map(str,offsets))
        if key in checks:
            return checks[key]["status"]
        engine.ties = lambda g:[original(g)[i] for i in offsets]
        tried = []
        status = "UNSAT"
        for entry in seeds:
            case = engine.solve(rows,entry["seed"],gap)
            tried.append(case["status"])
            if "key" in case:
                status = "SAT"
                break
            if case["status"]=="UNKNOWN":
                status = "UNKNOWN"
        checks[key] = dict(status=status,tried=tried)
        return status

    assert test([])=="SAT"
    for i in range(24):
        subset = [d for d in retained if d!=i]
        if test(subset)=="UNSAT":
            retained = subset
    assert test(retained)=="UNSAT"
    assert all(test([d for d in retained if d!=i])=="SAT" for i in retained)
    results[name] = dict(core=retained,checks=checks)
    print(gap,retained,flush=True)
paths = (source,prior,here/"symbolic_tails.py",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"tail_core_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
