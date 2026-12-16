"""Prefix-pruned seven-edit mask enumeration, followed by consecutive-swap geometry."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import json
from naugam_common_circle_bounds import plausible,rows,src
from naugam_stutter_geometry import fit

here=Path(__file__).parent
a,b=[rows[n][21:43] for n in ("E4","E5")]
def test(task):
    stop,mask,geom=task
    status=fit(a[:stop],b[:stop],mask,4000 if geom else 1500,geom)[0]
    return mask,status

if __name__=="__main__":
    prior=here/"naugam_common_circle_witness.json"
    good=tuple(t-21 for t in json.loads(prior.read_bytes())["edits_raw"])
    assert plausible(a,b,good)
    candidates=[(0,)+s for s in combinations(range(1,22),6) if plausible(a,b,(0,)+s)]
    trace=[]
    with ProcessPoolExecutor(max_workers=12) as pool:
        for geom,stops in [(False,[5,8,12,16,19,22]),(True,[5,8,12,16,19,22])]:
            for stop in stops:
                if not candidates:break
                def prefix(mask):return tuple(t for t in mask if t<stop)
                prefixes=sorted({prefix(m) for m in candidates}|{prefix(good)})
                checks=dict(pool.map(test,[(stop,m,geom) for m in prefixes],chunksize=2))
                assert checks[prefix(good)]!="unsat"
                candidates=[m for m in candidates if checks[prefix(m)]!="unsat"]
                info=dict(stop=stop,geometry=geom,checked=len(checks),remaining=len(candidates),
                          unknown=sum(v=="unknown" for v in checks.values()),positive=checks[prefix(good)])
                trace.append(info)
                print(info,flush=True)
    paths=(src,prior,Path(__file__),here/"naugam_common_circle_bounds.py",here/"naugam_stutter_geometry.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(trace=trace,remaining=candidates,
        coordinates="Raw1 common deck, stutter raw[21,43); mask offsets relative to raw21. No alphabet restriction; only UNSAT prunes. All target exposed.",
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
