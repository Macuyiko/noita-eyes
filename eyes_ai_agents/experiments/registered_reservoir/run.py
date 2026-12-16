import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.reservoir_shared_prefix.branch import test
from experiments.reservoir_shared_prefix.run import solve
from experiments.reservoir_conflict_core.run import forces
from experiments.caboose_gap_policy.run import close

FILES=["data/corpus.json","experiments/marker_policy_dependence/result.json",
       "experiments/caboose_flanks/continuation.json",
       "experiments/reservoir_shared_prefix/branch.py","experiments/reservoir_shared_prefix/run.py",
       "experiments/reservoir_conflict_core/run.py","experiments/caboose_gap_policy/run.py",
       "experiments/registered_reservoir/PLAN.md","experiments/registered_reservoir/run.py"]
corpus,registered,gaps=[json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
rows={n:corpus["full"][n][1:] for n in corpus["names"]}
assert sum(map(len,rows.values()))==1027
windows=registered["maximal"]
assert {w[1] for w in windows if w[0]=="E4" and w[2]=="E5"}=={57,68}
assert [c["boundary"] for c in gaps["cases"]]==[11,12]
copies=(("E2",45),("E2",80),("W1",40),("W1",70))
cases={}
selected=False
for keep,boundary in [(None,12),(57,11),(57,12),(68,11),(68,12)]:
    base=[] if keep is None else [w for w in windows if w[0]!="E4" or w[2]!="E5" or w[1]==keep]
    additions=[[(n,t+k-1+2*(n=="W1" and k>=boundary)) for n,t in copies] for k in range(24)]
    groups=close(additions+[[(a,i+t-1),(b,j+t-1)] for a,i,b,j,L in base for t in range(L)])
    hidden=set().union(*(forces(rows,g) for g in groups))
    possible=sorted(set(range(83))-hidden)
    checked=test(rows,groups,set(possible),20)
    name=f"{keep}/{boundary}"
    result=dict(windows=base,boundary=boundary,groups=groups,hidden=sorted(hidden),branch=checked)
    print(name,len(hidden),checked,flush=True)
    if checked["status"]=="sat" and not selected:
        selected=True
        physical=solve(rows,groups,possible,45)
        result["physical"]=physical
        print(name,"physical",physical["status"],physical.get("replay",{}).get("status"),flush=True)
    cases[name]=result
hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
(HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,cases=cases),indent=2)+"\n")
