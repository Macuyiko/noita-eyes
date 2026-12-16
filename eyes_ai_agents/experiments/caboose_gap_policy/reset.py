import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.switched_symbol_classes.run import close,observations
from experiments.switched_slot_transport.run import fixture

files = ["data/corpus.json","experiments/caboose_gap_policy/result.json",
         "experiments/toggle27_reset/result.json","experiments/caboose_gap_policy/RESET_PLAN.md",
         "experiments/caboose_gap_policy/reset.py","experiments/switched_symbol_classes/run.py",
         "experiments/switched_slot_transport/run.py"]
corpus,previous,shared = [json.loads((ROOT/p).read_bytes()) for p in files[:3]]
rows = {n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
observed,_ = observations(rows,83,[],{})
states = {cell:i*83 for i,cell in enumerate((n,t) for n,row in rows.items() for t in range(len(row)+1))}
links = [(states[tuple(a)]+v,states[tuple(b)]+v) for a,b in shared["links"] for v in range(83)]
fixture()
results = {}
for name in ("P4","P4_data"):
    results[name] = []
    for branch in previous["results"][name]["cases"]:
        groups = branch["groups"]
        anchors = [(observed(tuple(g[0])),observed(tuple(c))) for g in groups for c in g[1:]]
        result = close(rows,groups,83,anchors+links,[])
        print(name,branch["boundary"],branch["tie"],result["status"],len(result["trace"]),flush=True)
        results[name].append(dict(boundary=branch["boundary"],tie=branch["tie"],result=result))
hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
(HERE/"reset.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")
