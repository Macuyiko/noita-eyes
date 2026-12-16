import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.affine_eye_drift.run import inspect,pairs,rules

files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/affine_eye_drift/result.json","experiments/affine_eye_drift/PURE_PLAN.md",
         "experiments/affine_eye_drift/pure.py","experiments/affine_eye_drift/run.py",
         "experiments/eye_weight_drift/run.py"]
corpus,policy,previous = [json.loads((ROOT/p).read_bytes()) for p in files[:3]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
policies = {p["name"]:p["groups"] for p in policy["policies"]
            if p["name"] in ("full139","P4","P4_data")}
tables = {tuple(rule):m for rule,m in rules()}


def all_states(table):
    result = {}
    for n,row in rows.items():
        q = 0
        a = 1
        b = {}
        for t,v in enumerate(row[1:],1):
            result[n,t] = (q,{v:a,**b})
            m = table[q*83+v]
            a = a*m%83
            b = {i:w*m%83 for i,w in b.items()}
            index = 83+q*83+v
            b[index] = (b.get(index,0)+1)%83
            b = {i:w for i,w in b.items() if w}
            q ^= v==27
    return result


results = []
for branch in previous["results"]:
    selected = [p for p,w in branch["witnesses"].items() if w is None]
    if not selected:
        continue
    rule = branch["rule"]
    states = all_states(tables[tuple(rule)])
    witnesses = {p:inspect(states,list(pairs(states,policies[p]))) for p in selected}
    results.append(dict(rule=rule,witnesses=witnesses))
    if any(w is None for w in witnesses.values()):
        print(rule,"open",flush=True)
print(len(results), {p:sum(r["witnesses"][p] is None for r in results) for p in policies})
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"pure.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
