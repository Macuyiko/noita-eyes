"""Frozen random-data cost decision, only after preflight PASS."""
import hashlib,json,time
from pathlib import Path
import numpy as np
import gpu
HERE=Path(__file__).resolve().parent
assert json.loads((HERE/'preflight.json').read_text())['status']=='PASS'
rng=np.random.default_rng(113002);n=4096;lengths=[65,67,77,67,90,81,78,79,75]
assert sum(lengths)==679
table=rng.integers(0,82,size=(n,679),dtype=np.uint8);p=rng.uniform(.01,1,27);p/=p.sum()
weights=rng.uniform(.01,1,27**4).reshape(-1,27);quad=np.log(weights/weights.sum(axis=1)[:,None]).ravel()
started=time.monotonic();engine=gpu.Engine(table,lengths,quad,p)
keys=rng.choice(27,size=(n,82),p=p).astype(np.int32);seeds=rng.integers(1,2**32,size=n,dtype=np.uint32)
engine.initialize(keys,seeds,1000);initialization=time.monotonic()-started
# First launch warmup uses disjoint fresh initialization before timed run.
engine.advance(0,1);engine.initialize(keys,seeds,1000)
started=time.monotonic();engine.advance(0,1000);seconds=time.monotonic()-started
snap=engine.snapshot();fresh=gpu.score_maps(table,snap['best'],engine.w,quad,engine.mono)
error=float(np.max(np.abs(fresh-snap['totals'][:,1])));assert error<1e-6
extrap={str(steps):seconds*(131070/n)*(2*steps/1000) for steps in (50000,10000)}
chosen=next((steps for steps in (50000,10000) if extrap[str(steps)]<=600),None)
result=dict(status='PASS',rows=n,length=679,windows=engine.g,alphabet=27,proposals_per_row=1000,seconds=seconds,
            initialization_seconds=initialization,full_seed_screen_extrapolated_seconds=extrap,
            chosen_screen_steps_per_restart=chosen,screen_restarts=2,refinement_top=256,refinement_restarts=8,refinement_steps=250000,
            fresh_score_max_error=error,preflight_sha256=hashlib.sha256((HERE/'preflight.json').read_bytes()).hexdigest(),
            hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['benchmark.py','gpu.py','profile.cu','PERF_PROTOCOL.md']},
            meaning='Synthetic throughput and numerical consistency only; not recovery, target fit or exclusion.')
(HERE/'benchmark.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
