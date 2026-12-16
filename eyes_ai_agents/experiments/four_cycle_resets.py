"""Common four-card orbit with panel-specific phase or internal layout."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np

WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),
         ('E1',34,50,'W1',34),('W1',34,57,'W1',64)]


def phase_fit(rows,start,alphabet=range(83)):
    masks=[[(sum(1<<j for j,row in enumerate(rows) if c in row[start+(par-start)%2::2])) for par in (0,1)] for c in range(83)]
    fits=[];best=0
    for phases in range(0,1<<len(rows),2):
        pools=[[],[]]
        for c in alphabet:
            even,odd=masks[c]
            for parity in (0,1):
                flips=phases if parity==0 else ~phases
                if not(even&flips or odd&~flips):pools[parity].append(c)
        score=sum(min(2,len(g)) for g in pools)
        if score>best:best=score;example=(phases,pools)
        if score==4:fits.append(phases)
    return dict(count=len(fits),max_slots=best,example=example)


def charts(row,labels,start):
    r=[]
    for perm in itertools.permutations(labels):
        heads=np.array([(perm.index(c)+t)%4 if c in labels else -1 for t,c in enumerate(row)])
        if np.all(np.isin(heads[start:],[-1,0,2])):r.append(heads)
    return np.array(r)


def evaluate(rows,start):
    # Every panel may give the same four labels an arbitrary placement.
    eo=[(set(row[start+(0-start)%2::2]),set(row[start+(1-start)%2::2])) for row in rows.values()]
    eligible=set(range(83))-set.union(*(e&o for e,o in eo))
    records=[]
    for labels in itertools.combinations(sorted(eligible),4):
        if any(len(set(labels)&side)>2 for pair in eo for side in pair):continue
        pos={a:charts(row,labels,start) for a,row in rows.items()}
        assert all(len(v)>0 for v in pos.values())
        costs=[]
        for a,s,e,b,t in WINDOWS:
            src=pos[a][:,s:e];dst=pos[b][:,t:t+e-s]
            if a==b:costs.append(np.sum(src!=dst,axis=1))
            else:costs.append(np.sum(src[:,None,:]!=dst[None,:,:],axis=2))
        # Minimize over common panel layouts. The E4 comparisons share the E4
        # chart; the E1/W1 comparison and W1 self-repeat share the W1 chart.
        terms=[int(costs[0].min()),costs[1].min(axis=1),costs[2].min(axis=1),costs[3].min(axis=0),costs[4]]
        loss=[]
        for mask in range(32):
            a,b,c,d,e=[int(bool(mask&(1<<i))) for i in range(5)]
            loss.append(a*terms[0]+int(np.min(b*terms[1]+c*terms[2]))+int(np.min(d*terms[3]+e*terms[4])))
        records.append(dict(labels=labels,loss=loss))
    return dict(eligible=sorted(eligible),quartets=records,
                exact_counts=[sum(v['loss'][m]==0 for v in records) for m in range(32)],
                minima=[min(v['loss'][m] for v in records) for m in range(32)])


def reset_powers(rows,start,quartets):
    # The three unordered ways to partition a quartet into two parity pairs.
    # A fixed relabeling permutes these splits. Permit an arbitrary extra
    # cut per panel, so only same-versus-opposite parity within a panel matters.
    perms=list(itertools.permutations(range(4)));fits=[]
    for rec in quartets:
        labels=rec['labels'];observed=[]
        for row in rows.values():
            observed.append([[t%2 for t in range(start,len(row)) if row[t]==c] for c in labels])
        for initial in (3,5,9):
            for perm in perms:
                mask=initial
                for obs in observed:
                    shifts={(mask>>i&1)^p for i,v in enumerate(obs) for p in v}
                    if len(shifts)>1:break
                    mask=sum(((mask>>i)&1)<<perm[i] for i in range(4))
                else:
                    fits.append(dict(labels=labels,initial=initial,perm=perm))
    return fits

def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1642);controls=[]
    for _ in range(12):
        labels=rng.sample(range(83),4);offsets=[rng.randrange(4) for a in rows]
        plant=[]
        for row,d in zip(rows.values(),offsets):
            plant.append([labels[(rng.choice([0,2])-d-t)%4] for t,c in enumerate(row)])
        for s in (0,1):
            # Other labels can be absent, so verify the planted phase directly.
            for j,row in enumerate(plant):
                assert all((labels.index(c)+t+offsets[j])%2==0 for t,c in enumerate(row) if t>=s)
            assert phase_fit(plant,s,labels)['count']>0
        # All panel placements produce identical chosen heads on tied windows.
        control={}
        # Globally constant read-head zero makes every equality true.
        for j,(a,row) in enumerate(rows.items()):
            perm=rng.sample(labels,4)
            seq=[perm[(-t)%4] for t in range(len(row))]
            control[a]=charts(seq,labels,0)
        assert all(any(np.all(arr==0) for arr in opts) for opts in control.values())
        controls.append(hashlib.sha256(bytes(labels+offsets)).hexdigest())
    out=[]
    for s in (0,1):
        ph=phase_fit(list(rows.values()),s);ev=evaluate(rows,s)
        print(s,ph,len(ev['quartets']),[(m,ev['exact_counts'][m],ev['minima'][m]) for m in [1,2,4,8,16,3,5,6,7,23,31]],flush=True)
        forced=[v['labels'] for v in ev['quartets'] if v['loss'][3]==0]
        assert forced==[(27,39,52,82)]
        q=set(forced[0]);w=rows['W1']
        conflicts=[t for t in range(34,57) if (w[t] in q)!=(w[t+30] in q)]
        assert conflicts==[55] and (w[55],w[85])==(43,82)
        powers=reset_powers(rows,s,ev['quartets'])
        print('powers',len({tuple(v['labels']) for v in powers}),'forced fits',sum(tuple(v['labels'])==forced[0] for v in powers))
        out.append(dict(phases=ph,private=ev,powers_with_cuts=powers,forced=forced,conflicts=conflicts))
    files=[Path(__file__),corpus]
    here.joinpath('four_cycle_resets.json').write_text(json.dumps(dict(results=out,controls=controls,windows=WINDOWS,
        coordinates='raw0 half-open windows held fixed; full nine panels with raw0 or raw1 first read; all preexposed',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()


