import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/release_head_words/result.json","experiments/pair_route_construction/split.json",
         "experiments/release_head_words/HIDDEN_PLAN.md","experiments/release_head_words/hidden.py"]
corpus,policy,passage,old = [json.loads((root/p).read_bytes()) for p in files[:4]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
policies = {p["name"]:p["groups"] for p in policy["policies"] if p["name"] in ("full139","P4","P4_data")}
policies["caboose"] = passage["results"]["caboose"]["groups"]
fitted = set(old["candidate"]["hidden"])
results = {}
for name,groups in policies.items():
    reasons = {}
    for group in groups:
        for n,t in group:
            v = rows[n][t+1]
            if v in rows[n][1:t+1]:
                continue
            for m,u in group:
                if rows[m][u+1]!=v and v not in rows[m][1:u+1]:
                    reasons.setdefault(v,[[n,t+1],[m,u+1]])
    values = sorted(reasons)
    result = dict(hidden=values,head_upper=83-len(values),missing_from_fitted=sorted(set(values)-fitted),
                  reasons=reasons)
    results[name] = result
    print(name,len(values),result["head_upper"],len(result["missing_from_fitted"]))
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
(here/"hidden.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
