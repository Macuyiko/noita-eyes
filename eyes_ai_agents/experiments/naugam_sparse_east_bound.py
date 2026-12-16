"""Freeze the unique two-swap relative map for 22 common inputs; bound later substitutions."""
from pathlib import Path
import json,itertools
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from naugam_common_circle_bounds import plausible
from naugam_stutter_geometry import fit
here=Path(__file__).parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
phi={77:33,33:77,44:21,21:44}
a=rows['E4'][23:43];b=[phi.get(c,c) for c in rows['E5'][23:43]]
def test(job):
    n,m,g=job
    return m,fit(a[:n],b[:n],m,2000,g)[0]
if __name__=="__main__":
    assert rows['E4'][1:23]==[phi.get(c,c) for c in rows['E5'][1:23]]
    trace=[]
    with ProcessPoolExecutor(max_workers=10) as pool:
        for cap in range(1,10):
            candidates=[(0,)+tail for tail in itertools.combinations(range(1,20),cap-1) if plausible(a,b,(0,)+tail)]
            for geom in [False,True]:
                for stop in [4,8,13,16,20]:
                    if not candidates:break
                    def prefix(m):return tuple(i for i in m if i<stop)
                    masks=sorted(set(map(prefix,candidates)))
                    statuses=dict(pool.map(test,[(stop,m,geom) for m in masks],chunksize=2))
                    candidates=[m for m in candidates if statuses[prefix(m)]!='unsat']
                    trace.append([cap,geom,stop,len(masks),len(candidates),sum(s=='unknown' for s in statuses.values())])
            print(cap,len(candidates),flush=True)
            if candidates:break
    paths=[src,Path(__file__),here/'naugam_common_circle_bounds.py',here/'naugam_stutter_geometry.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(lower=cap,masks_raw=[[23+i for i in m] for m in candidates],trace=trace,relative_map=phi,coords="Full positions zero-based, raw[1,23) equal inputs; differences counted on raw[23,43). Any nonzero D, arbitrary rotation, unrestricted input window. All target exposed. Only UNSAT or necessary combinatorial violations prune.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
