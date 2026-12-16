from itertools import combinations
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.destination_xor.run import solve

files = ["data/corpus.json","experiments/xgak_policy_closure/result.json",
         "experiments/destination_xor/run.py","experiments/affine_eye_drift/SIGN_PLAN.md",
         "experiments/affine_eye_drift/signs.py"]
corpus,policy = [json.loads((ROOT/p).read_bytes()) for p in files[:2]]
rows = corpus["full"]
assert sum(map(len,rows.values()))==1036
states = {}
for n,row in rows.items():
    phase = mask = 0
    for t,v in enumerate(row[1:],1):
        states[n,t] = (v, phase, mask, v not in row[1:t])
        mask ^= 1 << (phase*83+v)
        phase ^= v==27
results = {}
for p in policy["policies"]:
    if p["name"] not in ("full139","P4","P4_data"):
        continue
    label = {(n,t+1):i for i,g in enumerate(p["groups"]) for n,t in g}
    pairs = []
    for g in p["groups"]:
        for (n,t),(m,u) in combinations(g,2):
            a,b = (n,t+1),(m,u+1)
            c,d = (n,t+2),(m,u+2)
            if c not in label or d not in label or label[c]!=label[d]:
                continue
            x,y,z,w = [states[k] for k in (a,b,c,d)]
            if all(i[3] for i in (x,y,z,w)) and x[:2]==y[:2] and z[0]!=w[0]:
                pairs.append([a,b,x[2]^y[2]])
    assert any(a==("E3",30) and b==("W3",29) for a,b,_ in pairs)
    system = [(mask,1) for _,_,mask in pairs]
    result = solve(system)
    if result["status"]=="SAT":
        active = sum(1<<bit for bit in result["coefficients"])
        assert all((mask&active).bit_count()%2==1 for mask,_ in system)
    results[p["name"]] = dict(pairs=pairs,result=result)
    print(p["name"],len(pairs),result["status"])
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"signs.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
