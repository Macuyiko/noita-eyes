"""Locate the exact E2 prefix boundary for the four N1691 schedules."""
import json
import hashlib
from pathlib import Path
from stutter_third_cut import solve,rows,src,prior

here=Path(__file__).resolve().parent
seed=here/"stutter_third_cut.json"
records=json.loads(seed.read_bytes())["records"]
target=rows["E2"][1:]
def run():
    out=[]
    for rec in records:
        raw=rec["raw"]
        lo=next(v["n"] for v in rec["tests"] if "root" in v)
        hi=len(target)
        assert any(v["n"]==hi and v["status"]=="INFEASIBLE" for v in rec["tests"])
        trials=[]
        while hi-lo>1:
            mid=(hi+lo)//2
            r=solve(raw,[],target[:mid],60)
            trials.append(dict(n=mid,**r))
            print(raw,mid,r["status"],flush=True)
            if r["status"]=="INFEASIBLE":hi=mid
            elif "root" in r:lo=mid
            else:break
        out.append(dict(raw=raw,last_fit=lo,first_excluded=hi,trials=trials))
        files=(Path(__file__),here/"stutter_third_cut.py",seed,src,prior)
        Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
if __name__=="__main__":run()
