"""Single-lag model selection on six panels, evaluation on three full suffixes."""
from eye_recency_transfer import rows,groups,source,trail
from random import Random
from pathlib import Path
from hashlib import sha256
import numpy as np
import json

lags=np.arange(2,33)
weights=np.array([1.,0.125,.25,.5,.75,1.5,2.,3.,4.])

def score(data):
    panel={}
    for n,r in data.items():
        a=np.array(r)
        ix=np.arange(51,len(r))
        old=a[ix[:,None]-lags]
        hits=(old==a[ix,None]).sum(axis=0)
        eligible=(old!=a[ix-1,None]).sum(axis=0)
        panel[n]=hits[:,None]*np.log2(weights)-eligible[:,None]*np.log2(1+(weights-1)/82)
    results=[]
    for group in groups:
        train=sum(s for n,s in panel.items() if n not in group)
        test=sum(panel[n] for n in group)
        i,j=np.unravel_index(train.argmax(),train.shape)
        results.append([int(lags[i]),float(weights[j]),float(test[i,j])])
    return results

if __name__=="__main__":
    rng=Random(1995100)
    target=score(rows)
    controls=[sum(x[2] for x in score({n:trail(r,rng) for n,r in rows.items()})) for _ in range(999)]
    total=sum(x[2] for x in target)
    print(target,total,np.median(controls),sum(x>=total for x in controls))
    paths=(source,Path(__file__),Path(__file__).with_name("eye_recency_transfer.py"))
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(folds=target,bits=total,controls=controls,coordinates="Raw[51,end), prior exposures including lag-four excess. Adaptive follow-up after combined short band test. Same 31 lag and 9 weight choices per training fold and control; no holdout history skipped.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})))
