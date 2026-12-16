"""Repair the last W1 violation by changing the circle, with both forks checked."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
from naugam_joint_reunion_tail import forward,loss,refine,replay,root,rootdeck


@njit
def two_swaps(order,e,w,active):
    a=np.where(order==active)[0][0]
    for b in range(83):
        trial=order.copy()
        trial[a],trial[b]=trial[b],trial[a]
        for i in range(83):
            for j in range(i):
                trial[i],trial[j]=trial[j],trial[i]
                p,t=loss(trial,e,w)
                if p+t==0:
                    return True,trial
                trial[i],trial[j]=trial[j],trial[i]
    return False,order


if __name__=='__main__':
    base=Path(__file__).with_name('naugam_joint_reunion_tail.json')
    earlier=json.loads(base.read_bytes())['results']['target']
    source=root/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    rows={n:full[n] for n in ('E1','W1')}
    e,w=(np.array(rows[n]) for n in rows)
    _,raw25=forward(earlier['key'],earlier['replay']['E1']['heads'][:24])
    circle=np.array([raw25[i*33%83] for i in range(83)])
    ok,candidate=two_swaps(circle,e,w,w[70])
    method='two swaps'
    tries=0
    if not ok:
        method='anneal'
        for tries in range(1,129):
            candidate,val=refine(circle,e,w,1964000+tries,50000)
            if val==0:
                ok=True
                break
    result=None
    if ok:
        key=rootdeck(candidate,e)
        check=replay(key,rows)
        assert all(not v['bad'] for v in check.values())
        for n in rows:
            tape=check[n]['heads']
            for t in (25,33):
                _,before=forward(key,tape[:t-1])
                _,after=forward(before,tape[t-1:t+3])
                assert after==before[-32:]+before[:-32]
        result=dict(key=key,key_hash=hashlib.sha256(bytes(key)).hexdigest(),replay=check)
    print(ok,method,tries,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=result,method=method,tries=tries,
        coords='Entire exposed raw[1,end) E1/W1; W1 raw70 targeted after N1963; no held-out fit claim.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,base,Path(__file__),Path(__file__).with_name('naugam_joint_reunion_tail.py'))}),indent=1))
