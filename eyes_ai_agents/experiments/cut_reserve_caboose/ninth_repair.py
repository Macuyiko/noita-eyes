from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from common_reset import HERE,ROOT,solve
from symbolic_tails import replay

source = ROOT/"data/corpus.json"
prior = HERE/"ninth_result.json"
raw = json.loads(source.read_bytes())["full"]
rows = [raw["W1"][25:],raw["E2"][25:]]
assert sum(map(len,raw.values()))==1036
results = {}
for name,record in json.loads(prior.read_bytes())["results"].items():
    gap = int(name)
    variants = sorted({tuple(item["seed"]) for item in record["exact"]})
    cases = {}
    for offset,keep in ((16,(1,2,3)),(21,(0,2,3)),(21,(0,1,2))):
        tried = []
        for seed in variants:
            case = solve(rows,seed,gap,offset,(keep,),(15,20))
            if "key" in case:
                deck,classes = case["key"]
                assert [replay(row,deck,classes)[0] for row in rows]==case["heads"]
            tried.append(dict(seed=seed,case=case))
            if "key" in case:
                break
        cases[f"{offset},{keep}"] = tried
        print(gap,offset,keep,dict(Counter(item["case"]["status"] for item in tried)),flush=True)
    results[gap] = cases
paths = (source,prior,HERE/"NINTH_REPAIR_PLAN.md",HERE/"common_reset.py",
         HERE/"symbolic_tails.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"ninth_repair_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                        indent=2)+"\n")
