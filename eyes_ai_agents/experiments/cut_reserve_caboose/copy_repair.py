from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import symbolic_tails as engine

here,root = engine.HERE,engine.ROOT
source = root/"data/corpus.json"
inventory = here/"dense_propagated_result.json"
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
rows = [raw["W1"][40:],raw["E2"][45:]]
original = engine.ties
results = {}
partitions = [(tuple(j for j in range(4) if j!=i),) for i in range(4)]
partitions += [(pair,tuple(i for i in range(4) if i not in pair))
               for pair in combinations(range(4),2) if 0 in pair]
for name,record in json.loads(inventory.read_bytes())["results"].items():
    gap = int(name)
    groups = original(gap)
    seeds = sorted({tuple(w["bits"]) for w in record["case"]["wins"]})
    cases = []
    for d in (16,21):
        for blocks in partitions:
            retained = groups[:d]+groups[d+1:]+[tuple(groups[d][j] for j in b) for b in blocks]
            engine.ties = lambda g:retained
            tried = []
            status = "UNSAT"
            for seed in seeds:
                case = engine.solve(rows,seed,gap)
                entry = dict(seed=seed,status=case["status"],seconds=case["seconds"])
                tried.append(entry)
                if case["status"]=="UNKNOWN":
                    status = "UNKNOWN"
                if "key" in case:
                    status = "SAT"
                    values = [case["heads"][p][t] for p,t in groups[d]]
                    assert len(set(values))>1
                    case["exception_values"] = values
                    entry["witness"] = case
                    break
            cases.append(dict(offset=d,blocks=blocks,status=status,tried=tried))
            print(gap,d,blocks,status,flush=True)
    results[name] = cases
paths = (source,inventory,here/"symbolic_tails.py",here/"COPY_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"copy_repair_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                       indent=2)+"\n")
