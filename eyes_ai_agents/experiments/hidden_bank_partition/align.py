import hashlib
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["experiments/hidden_bank_partition/result.json",
         "experiments/xgak_policy_closure/result.json",
         "experiments/hidden_bank_partition/ALIGN_PLAN.md",
         "experiments/hidden_bank_partition/align.py"]
result,policies = [json.loads((root/p).read_bytes()) for p in files[:2]]
rows = result["paths"]
checks = {}
for p in policies["policies"]:
    if p["name"] not in ("full139","P4","P4_data"):
        continue
    words = [[rows[n][t] for n,t in g] for g in p["groups"]]
    checks[p["name"]] = [sum(len(set(w))==1 for w in words),len(words),
                         sum(a==b for w in words for a,b in combinations(w,2)),
                         sum(len(w)*(len(w)-1)//2 for w in words)]
print(checks)
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"align.json").write_text(json.dumps(dict(hashes=hashes,checks=checks))+"\n")
