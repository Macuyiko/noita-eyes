"""Close the smaller E2 trigger budgets below the best exhibited physical tape."""
import json,hashlib
from pathlib import Path
from stutter_weak_packing import physical_tapes,old,data,src,prior
here=Path(__file__).parent
idx=old["repeat_positions"]["indices"]
cases=[]
for _,p,t,d in old["repeat_positions"]["survivors"]:
    r=physical_tapes(t+1,d,idx,data["E2"][1:],2,1000000)
    cases.append(dict(raw=t+1,delta=d,**r))
print("<=2",sum(bool(r["leaves"]) for r in cases),sum(r["ended"] for r in cases),sum(r["nodes"] for r in cases))
source=here/"stutter_weak_packing.json"
w=[r for r in json.loads(source.read_bytes())["records"] if r["leaves"]]
print("3-trigger examples",[(r["raw"],r["delta"],r["leaves"][0]["hits"]) for r in w if len(r["leaves"][0]["hits"])==3])
files=(Path(__file__),here/"stutter_weak_packing.py",here/"stutter_weak_phase.py",source,src,prior)
Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=cases,scope="At most two E2 trigger reads, full three bodies and the twelve W1 ties, all 51 candidate schedules.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
