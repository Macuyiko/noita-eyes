"""Deletion-based alphabet reduction for the first feasible opening tape, same budget on reversal."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from scipy.optimize import linear_sum_assignment
from binary_stutter_capacity import decode,rows_for

HERE=Path(__file__).resolve().parent


def reduce_layout(streams,tape,rows,classes,orders):
    n=len(classes)
    labels=sorted(set().union(*map(set,streams)))
    ids={c:i for i,c in enumerate(labels)}
    eligible=np.ones((len(labels),n),dtype=bool)
    masks=np.zeros((n,len(labels),n),dtype=bool)
    slots=np.arange(n)
    for t,b in enumerate(tape):
        for stream in streams:
            i=ids[stream[t]]
            eligible[i]&=classes[slots]==b
            masks[slots,i,np.arange(n)]=True
        slots=rows[b][slots]
    best=None
    for order in orders:
        allowed=eligible.copy()
        remaining=set(order)
        for h in order:
            trial=allowed & ~masks[h]
            idx,cols=linear_sum_assignment(~trial)
            if trial[idx,cols].all():
                allowed=trial
                remaining.remove(h)
        if best and len(remaining)>=best['size']:continue
        idx,cols=linear_sum_assignment(~allowed)
        assert allowed[idx,cols].all()
        root=[-1]*n
        for i,col in zip(idx,cols):root[col]=labels[i]
        free=iter(sorted(set(range(n))-set(labels)))
        root=[v if v>=0 else next(free) for v in root]
        reduced=np.array([v if i in remaining else -1 for i,v in enumerate(classes)])
        used=set()
        for stream in streams:
            heads=decode(stream,root,rows,reduced)
            assert len(heads)==len(tape) and [int(reduced[h]) for h in heads]==tape
            used.update(heads)
        assert used==remaining
        best=dict(size=len(remaining),heads=sorted(remaining),root=root)
    return best


def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'binary_stutter_capacity.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    traces=[full[n][:50] for n in ('E1','W1')]
    out=[]
    for r in json.loads(prior.read_bytes())['records']:
        rows=np.array(rows_for(r['seed']))
        classes=np.array(r['classes'])
        heads=np.where(classes>=0)[0].tolist()
        rng=random.Random(r['seed']+1620)
        orders=[rng.sample(heads,len(heads)) for _ in range(16)]
        result={}
        for mode,streams in [('target',traces),('reverse',[s[::-1] for s in traces])]:
            first=r['results'][mode]['first']
            result[mode]=reduce_layout(streams,first['tape'],rows,classes,orders)
        out.append(dict(seed=r['seed'],results=result))
    print([[r['results'][mode]['size'] for r in out] for mode in ('target','reverse')])
    files=[source,prior,Path(__file__),HERE/'binary_stutter_capacity.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
