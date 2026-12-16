"""Conditional extension away from the actual shared E4/E5 isomorph core."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from numba import njit
from rare_symbols_column_occupancy import tables,verify_sample

@njit
def wings(matrix,e4,e5):
    out=np.zeros((2,2),np.int64)
    for side in range(2):
        f=np.full(83,-1);inv=np.full(83,-1)
        for t in range(68,90):
            a,b=matrix[t,e4],matrix[t+1,e5]
            assert a!=b and (f[a]<0 or f[a]==b) and (inv[b]<0 or inv[b]==a)
            f[a]=b;inv[b]=a
        for offset in range(1,len(matrix)):
            t=68-offset if side==0 else 89+offset
            if t<0 or t+1>=len(matrix):break
            a,b=matrix[t,e4],matrix[t+1,e5]
            if min(a,b)<0 or a==b or (f[a]>=0 and f[a]!=b) or (inv[b]>=0 and inv[b]!=a):break
            out[side,0]+=1
            if f[a]>=0:out[side,1]+=1
            f[a]=b;inv[b]=a
    return out

@njit
def simulate(v,g,s,orig,bounds,n,e4,e5):
    np.random.seed(20251)
    hits=np.zeros((2,3),np.int64);joint=0
    target=wings(orig,e4,e5)
    sample=orig.copy()
    for _ in range(n):
        for k in range(len(bounds)-1):
            start,end=bounds[k],bounds[k+1]
            # Wings stop when the first contradictory cell is reached. Sample
            # all columns so flanks can extend to either panel boundary.
            while True:
                valid=True
                for t in range(start,end):
                    if 68<=t<=90:
                        sample[t]=orig[t]
                    else:
                        vrow=v[t].copy()
                        for i in range(len(vrow)-1,0,-1):
                            if s[t,i]==0:continue
                            idx=np.flatnonzero(s[t,:i+1]==s[t,i])
                            j=idx[np.random.randint(len(idx))]
                            vrow[i],vrow[j]=vrow[j],vrow[i]
                        for i in range(len(vrow)):
                            if g[t,i]>=0:sample[t,i]=vrow[g[t,i]]
                    if t>start and np.any((sample[t]>=0)&(sample[t]==sample[t-1])):
                        valid=False;break
                if valid:break
        z=wings(sample,e4,e5)
        for side in range(2):
            length=z[side,0]>=target[side,0];repeat=z[side,1]>=target[side,1]
            hits[side,0]+=length;hits[side,1]+=repeat;hits[side,2]+=length and repeat
        joint+=z[0,1]>=target[0,1] and z[1,1]>=target[1,1]
    return target,hits,joint,sample

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'rare_symbols_column_occupancy.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    v,g,s,orig,b=tables(list(panels.values()))
    n=20000
    target,hits,joint,sample=simulate(v,g,s,orig,b,n,list(panels).index('E4'),list(panels).index('E5'))
    verify_sample(orig,sample);assert np.array_equal(sample[68:91],orig[68:91])
    out=dict(runs=n,seed=20251,target=target.tolist(),at_least_length_repeats_both=hits.tolist(),joint_repeat_count=joint,
             coords='Retrospective chosen core E4 raw[68:90) vs E5 raw[69:91); freeze ALL panel entries at raw[68:91), other offsets distributed as N2024 conditional on those frozen columns. Each flank extends independently from the core until first collision. Compare added length and added redundant positions. Positions, alignment and boundaries previously exposed; descriptive local comparison only.',
             hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print(target,hits,joint)
