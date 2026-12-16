from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.whole_eye_routes.run import small_classes,packing,construct
from experiments.visible_hidden_routes.run import constraints

files = ["data/corpus.json","experiments/whole_eye_routes/result.json",
         "experiments/whole_eye_routes/run.py","experiments/whole_eye_routes/PHYSICAL_PLAN.md",
         "experiments/whole_eye_routes/physical.py","experiments/visible_hidden_routes/run.py"]
corpus = json.loads((ROOT/files[0]).read_bytes())
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
results = {}
for name in ("current","previous"):
    keys = {(n,t):v if name=="current" else row[t-1] if t else -1
            for n,row in rows.items() for t,v in enumerate(row)}
    req = constraints(rows,keys)
    domain,small,_,_,eligible = small_classes(keys,req)
    forbidden = {}
    for n,row in rows.items():
        seen = 0
        for t,v in enumerate(row):
            seen |= 1<<v
            forbidden.setdefault((n,keys[n,t]),(t,seen))
        forbidden[n,None] = len(row),seen

    def hub_options(group):
        used = 0
        for n in rows:
            time,bits = min((forbidden.get((n,k),forbidden[n,None]) for k in group),
                            default=forbidden[n,None])
            used |= bits
        return ((1<<83)-1)^used

    physical = [(g,m) for g,m in small if hub_options(g)]
    minimum = {v:5 for v in domain}
    for g,_ in physical:
        for v in g:
            minimum[v] = min(minimum[v],len(g))
    counts = [sum(len(g)==k for g,_ in physical) for k in range(1,5)]
    base = int(sum(Fraction(1,s) for s in minimum.values()))
    upper,decisions = packing(domain,physical,base)
    witness = construct(rows,keys,domain,physical,eligible)
    print(name,counts,upper,decisions,len(witness["groups"]),flush=True)
    results[name] = dict(counts=counts,upper=upper,minimum=minimum,
                         decisions=decisions,witness=witness)
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"physical.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")
