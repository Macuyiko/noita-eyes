import hashlib
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from experiments.reservoir_shared_prefix.run import solve
from experiments.reservoir_conflict_core.run import forces

files=["data/corpus.json","experiments/release_head_words/hidden.json",
       "experiments/reservoir_shared_prefix/run.py","experiments/reservoir_conflict_core/run.py",
       "experiments/caboose_flanks/continuation.json",
       "experiments/registered_reservoir/CONSTRUCT_PLAN.md","experiments/registered_reservoir/construct.py"]
corpus,previous,source=[json.loads((root/p).read_bytes()) for p in (files[0],files[1],files[4])]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
assert 12 in [c["boundary"] for c in source["cases"]]
groups=[[(n,t+k-1+2*(n=="W1" and k>=12)) for n,t in
         (("E2",45),("E2",80),("W1",40),("W1",70))] for k in range(24)]
domain=sorted(set(range(83))-set(previous["results"]["P4"]["hidden"])-set().union(*(forces(rows,g) for g in groups)))
assert 66 in domain
result=solve(rows,groups,domain,30)
print(domain,result["status"],len(result["history"]),result.get("active"),result.get("replay",{}).get("status"),flush=True)
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"construct.json").write_text(json.dumps(dict(hashes=hashes,groups=groups,domain=domain,result=result),indent=2)+"\n")
