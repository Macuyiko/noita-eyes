"""Frozen cost selection on random numeric data only; no language/corpus."""
import hashlib,json,time
from pathlib import Path
import numpy as np
import engine
HERE=Path(__file__).resolve().parent
assert json.loads((HERE/'preflight.json').read_text())['status']=='PASS_MECHANICS_ONLY'
rng=np.random.default_rng(117002);lengths=[65,67,77,67,90,81,78,79,75];rows=[]
for length in lengths:
    row=[]
    while len(row)<length:
        c=int(rng.integers(83))
        if not row or c!=row[-1]:row.append(c)
    rows.append(row)
p=rng.uniform(.01,1,27);p/=p.sum();weights=rng.uniform(.01,1,27**4).reshape(-1,27);quad=np.log(weights/weights.sum(axis=1)[:,None]).ravel();measurements=[]
def measure(n):
    started=time.monotonic();orders=engine.legal_orders(rows,n,rng);maps=rng.choice(27,size=(n,82),p=p).astype(np.int32);seeds=rng.integers(1,2**32,size=n,dtype=np.uint32);e=engine.Engine(rows,quad,p,orders,maps,seeds);init=time.monotonic()-started
    # Kernel warmup is not a language fit; measured run continues random states.
    e.advance(7.,0,1);started=time.monotonic()
    for at in range(0,10000,1000):e.advance(7.,at,1000)
    advance=time.monotonic()-started;started=time.monotonic();fresh=e.fresh_scores();accumulated=engine.cp.asnumpy(e.totals);assert np.all(np.isfinite(fresh)) and np.max(np.abs(fresh-accumulated))<1e-6
    parents,w=engine.systematic(fresh[:,0],15.,15*np.exp(np.log(.5/15)/128),float(rng.random()));seeds=rng.integers(1,2**32,size=n,dtype=np.uint32);e.resample(parents,seeds);refresh=time.monotonic()-started
    after=e.fresh_scores();assert np.max(np.abs(after-fresh[parents]))<1e-7
    result=dict(particles=n,initialization_seconds=init,advance_10000_seconds=advance,fresh_and_resample_seconds=refresh,epoch_seconds=advance+refresh,extrapolated_128_epochs_seconds=init+128*(advance+refresh),extrapolated_32_epochs_seconds=init+32*(advance+refresh),unique_resampled_parents=len(set(parents.tolist())))
    del e;engine.cp.get_default_memory_pool().free_all_blocks();print(json.dumps(result),flush=True);return result
measurements.append(measure(8192));chosen=None
if measurements[0]['extrapolated_128_epochs_seconds']<=600:chosen=dict(particles=8192,epochs=128)
else:
    measurements.append(measure(4096))
    if measurements[1]['extrapolated_128_epochs_seconds']<=600:chosen=dict(particles=4096,epochs=128)
    elif measurements[1]['extrapolated_32_epochs_seconds']<=600:chosen=dict(particles=4096,epochs=32)
result=dict(status='PASS_COST_ONLY' if chosen else 'UNKNOWN_RESOURCE_STOP',measurements=measurements,chosen=chosen,steps_per_epoch=10000,full_length=679,windows=652,alphabet=27,preflight_sha256=hashlib.sha256((HERE/'preflight.json').read_bytes()).hexdigest(),hashes={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in ['PERF_PROTOCOL.md','population.cu','engine.py','benchmark.py']},meaning='Random-data mechanics/cost only; no language recovery, Noita fit, key or exclusion.')
(HERE/'benchmark.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
