"""Maximum binary no-double alphabet; synchronized opening fits and frozen continuation."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import random
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linear_sum_assignment, milp
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


def layout(rows):
    n=len(rows[0])
    incidence=np.zeros((n,n))
    for perm in (np.arange(n),*rows):
        incidence[np.arange(n),perm]=1
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        res=milp(np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),
                 constraints=LinearConstraint(incidence,1,np.inf),
                 options=dict(time_limit=50,threads=1,mip_rel_gap=0))
    assert res.x is not None
    reserve=res.x>0.5
    assert np.all(incidence@reserve>=1)
    return reserve,int(np.ceil(res.mip_dual_bound-1e-6))


def fit(traces,tape,rows,classes):
    n=len(classes)
    domain=np.ones((n,n),dtype=bool)
    positions=np.arange(n)
    for t,b in enumerate(tape):
        allowed=classes[positions]==b
        for trace in traces:
            c=trace[t]
            domain[c]&=allowed
            if not np.any(domain[c]):return None
        positions=rows[b][positions]
    cards,slots=linear_sum_assignment(~domain)
    if not domain[cards,slots].all():return None
    root=np.empty(n,dtype=int)
    root[slots]=cards
    return root.tolist()


def decode(trace,root,rows,classes):
    positions=np.argsort(root)
    out=[]
    for c in trace:
        h=positions[c]
        if classes[h]<0:break
        out.append(int(h))
        positions=rows[classes[h]][positions]
    return out


def job(args):
    seed,full=args
    rng=random.Random(seed+1619)
    rows=np.array(rows_for(seed))
    reserve,bound=layout(rows)
    classes=np.array([-1 if v else rng.choice([b for b in (0,1) if reserve[rows[b,h]]]) for h,v in enumerate(reserve)])
    assert all(reserve[rows[b,h]] for h,b in enumerate(classes) if b>=0)
    traces=[full[n][:50] for n in ('E1','W1')]
    # Plant two physical independent texts with arbitrary common root and
    # a shared class tape. Recover some root with that tape, then replay.
    root=rng.sample(range(83),83);deck=np.array(root)
    plant=[[],[]];tape=[]
    for t in range(50):
        b=rng.randrange(2);tape.append(b)
        options=np.flatnonzero(classes==b).tolist()
        u=rng.choice(options);v=rng.choice(options) if 25<=t<29 or 33<=t<37 else u
        plant[0].append(int(deck[u]));plant[1].append(int(deck[v]))
        nxt=deck.copy();nxt[rows[b]]=deck;deck=nxt
    recovered=fit(plant,tape,rows,classes)
    assert recovered and all(len(decode(stream,recovered,rows,classes))==50 for stream in plant)
    tapes=[[rng.randrange(2) for _ in range(50)] for _ in range(512)]
    results={}
    for mode,streams in [('target',traces),('reverse',[r[::-1] for r in traces])]:
        first=None;count=0
        for t,word in enumerate(tapes):
            entry=fit(streams,word,rows,classes)
            if entry is None:continue
            count+=1
            if first is None:
                for s in streams:
                    heads=decode(s,entry,rows,classes)
                    assert len(heads)==50 and [int(classes[h]) for h in heads]==word
                first=dict(trial=t,tape=word,root=entry)
                if mode=='target':
                    first['decoded_lengths']={name:len(decode(r,entry,rows,classes)) for name,r in full.items()}
        results[mode]=dict(count=count,first=first)
    return dict(seed=seed,capacity=83-int(sum(reserve)),upper=83-bound,classes=classes.tolist(),results=results,plant_key_hash=hashlib.sha256(json.dumps([root,tape,classes.tolist()]).encode()).hexdigest())


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    with ProcessPoolExecutor(max_workers=8) as pool:
        out=list(pool.map(job,[(s,full) for s in range(1602763853,1602763869)]))
    print([(r['capacity'],r['upper'],r['results']['target']['count'],r['results']['reverse']['count']) for r in out])
    files=[source,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,raw_train=[0,50],budget=512,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
