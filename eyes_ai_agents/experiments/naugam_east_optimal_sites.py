"""Locate required and optional sites within an optimal E4/E5 edit pattern."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import json
from naugam_east_seven import a,b,test,here,plausible,src

if __name__=="__main__":
    prior=here/"naugam_common_circle_witness.json"
    good=tuple(t-21 for t in json.loads(prior.read_bytes())["edits_raw"])
    candidates=[(0,)+s for s in combinations(range(1,22),7) if plausible(a,b,(0,)+s)]
    trace=[]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for geom,stops in [(False,[5,8,12,16,19,22]),(True,[5,8,12,16,19,22])]:
            for stop in stops:
                def prefix(mask):return tuple(t for t in mask if t<stop)
                prefixes=sorted({prefix(m) for m in candidates})
                checks=dict(pool.map(test,[(stop,m,geom) for m in prefixes],chunksize=2))
                candidates=[m for m in candidates if checks[prefix(m)]!="unsat"]
                assert good in candidates
                info=[geom,stop,len(checks),sum(v=="unknown" for v in checks.values()),len(candidates)]
                trace.append(info)
                print(info,flush=True)
    forced=sorted(set.intersection(*map(set,candidates)))
    possible=sorted(set.union(*map(set,candidates)))
    print("forced",forced,"possible",possible)
    paths=(src,prior,Path(__file__),here/"naugam_east_seven.py",here/"naugam_common_circle_bounds.py",here/"naugam_stutter_geometry.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(trace=trace,remaining=candidates,forced=forced,possible=possible,
        coordinates="Offsets relative to raw21, raw[21,43); necessary patterns only. Full data exposed, eight total edits.",
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
