"""Read-head differences for repeated cards versus reachable clock advances."""
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from private_phase_joint import group_at,basis
from private_period_clock import edges,P

HERE=Path(__file__).resolve().parent

def returns(row,phase,b):
    # Rows of b express the schedule in coordinates of its surviving subspace.
    walk=np.vstack([np.zeros((1,b.shape[1]),dtype=np.int64),np.cumsum(b[(np.arange(len(row))+phase)%len(b)],axis=0)])%P
    times=defaultdict(list)
    for t,c in enumerate(row): times[c].append(t)
    pairs=[(t,s) for ts in times.values() for t,s in combinations(ts,2)]
    if not pairs:return np.empty((0,b.shape[1]),np.int64),[]
    t,s=np.array(pairs).T
    return (walk[s]-walk[t])%P,pairs

def guard(data,ph,b):
    step={tuple(v):i for i,v in enumerate(b)}
    for p,o in ph.items():
        differences,pairs=returns(data[p],o,b)
        for v,(t,s) in zip(differences,pairs):
            k=step.get(tuple(v))
            sign=1
            if k is None:
                k=step.get(tuple((-v)%P))
                sign=-1
            if k is not None:
                return dict(panel=p,card=data[p][t],t=t,s=s,step=k,sign=sign)
    return None

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    pairs=HERE/'private_phase_pairs.json'
    d=json.loads(source.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    w=json.loads(prior.read_bytes())['registered']
    pr=json.loads(pairs.read_bytes())['records']
    groups=[('west',('W1','E2','E1'),(0,2,6,7,8)),('east',('W4','E5','E4'),(1,3,4,5))]
    records={}
    for n in range(25,36):
        feasible=[]
        info={}
        for name,(anchor,second,third),ids in groups:
            links=edges({p:d[p] for p in (anchor,second,third)},[w[i] for i in ids])
            live=[];examples=[];before=0
            for rec in pr[name][str(n)]:
                for z in range(n):
                    ph={anchor:0,second:rec['offset'],third:z}
                    obj=group_at(links,ph,n)
                    if obj:
                        before+=1
                        eq,neq,b=obj
                        hit=guard(d,ph,b)
                        if hit is None:live.append((ph,eq,neq,b))
                        elif len(examples)<3:examples.append([ph,hit])
            info[name]=dict(before=before,after=len(live),examples=examples)
            feasible.append(live)
            if not live:break
        first=None;tested=0
        if len(feasible)==2:
            for wp,_,wn,wb in feasible[0]:
                for ep,ee,en,_ in feasible[1]:
                    for off in range(n):
                        tested+=1
                        eb=np.roll(wb,-off,axis=0)
                        c=basis(ee@eb%P,wb.shape[1])
                        b=wb@c%P
                        if not np.all(np.any(wn@b%P,axis=1)) or not np.all(np.any(en@(eb@c%P)%P,axis=1)):continue
                        ph={**wp,**{p:(o+off)%n for p,o in ep.items()}}
                        if guard(d,ph,b) is None:
                            first=dict(phases=ph,dimension=b.shape[1]);break
                    if first:break
                if first:break
        records[n]=dict(trios=info,joint_tested=tested,first=first)
        print(n,[(a,v['before'],v['after']) for a,v in info.items()],tested,first,flush=True)
    rng=random.Random(1677)
    steps=[17,22,31,37];heads=range(16)
    assert all((h+s)%P not in heads for h in heads for s in steps)
    plants=[]
    for i in range(24):
        ph={p:rng.randrange(4) for p in d};decks={p:rng.sample(range(P),P) for p in d}
        synthetic={}
        for p,row in d.items():
            pos=0;out=[]
            for t in range(len(row)):
                out.append(decks[p][(rng.choice(heads)+pos)%P])
                pos=(pos+steps[(t+ph[p])%4])%P
            synthetic[p]=out
        assert guard(synthetic,ph,np.array(steps).reshape(-1,1)) is None
        plants.append([ph,decks])
    out=dict(records=records,scope='Private phases/decks, one additive repeating clock; registered hypotheses, universal no doubles, all 1036 raw cells exposed. Passing is necessary only.',
             plant_sha256=hashlib.sha256(json.dumps(plants).encode()).hexdigest(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,pairs,Path(__file__),HERE/'private_phase_joint.py',HERE/'private_period_clock.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
