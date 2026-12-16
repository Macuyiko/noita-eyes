from hashlib import sha256
import json
from pathlib import Path

from fork_domains import HERE,ROOT,source,certificates

parent = HERE/"dense_propagated_result.json"
inventory = json.loads(parent.read_bytes())["results"]
# The last move of each fixed span cannot affect a read in that span.
seeds = {tuple(b&((1<<n)-1) for b,n in zip(w["bits"],(57,60)))
         for case in inventory.values() for w in case["case"]["wins"]}
assert len(seeds)==12
results = {}
for seed in sorted(seeds):
    result = certificates(seed,11,-1,(),3,limit=7)
    results[str(seed)] = result
    print(seed,result["shared"],len(result["survivors"]),flush=True)
paths = (source,parent,HERE/"fork_domains.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"fork_all_seed_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                                          indent=2)+"\n")
