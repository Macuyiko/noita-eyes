import json
from hashlib import sha256
from pathlib import Path
from collections import Counter
import itertools
import numpy as np

def eliminate(pairs,a,n=83):
    # For a!=1 translate Y so the pre-gap intercept vanishes. For a=1 the
    # last unknown before RHS is the unconstrained intercept.
    count=n+int(a==1)
    mat=np.zeros((len(pairs),count+1),np.int64)
    for i,(w,e,z) in enumerate(pairs):
        mat[i,e]+=1;mat[i,w]-=a
        if a==1:mat[i,n]=-1
        mat[i,-1]=z
    mat%=n
    pivots=[];i=0
    for j in range(count):
        choices=np.flatnonzero(mat[i:,j])
        if not len(choices):continue
        k=i+choices[0];mat[[i,k]]=mat[[k,i]]
        mat[i]=mat[i]*pow(int(mat[i,j]),-1,n)%n
        factors=mat[:,j].copy();factors[i]=0;mat=(mat-factors[:,None]*mat[i])%n
        pivots.append(j);i+=1
    if np.any(mat[i:,-1]):return 'inconsistent',{}
    free=sorted(set(range(count))-set(pivots))
    forms=np.zeros((count,len(free)+1),np.int64)
    for k,j in enumerate(free):forms[j,k]=1
    for k,j in enumerate(pivots):
        forms[j,:-1]=-mat[k,free]%n;forms[j,-1]=mat[k,-1]
    if len(set(map(tuple,forms[:n])))!=n:return 'forced collision',{}
    fixed={i:int(row[-1]) for i,row in enumerate(forms[:n]) if not np.any(row[:-1])}
    return 'open',fixed

def bounded_residue(x):
    return min(x%83,-x%83)

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'west_affine_master_clock.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    e,w=panels['E5'],panels['W4'];two=panels['E2']
    pairs=[(w[t+1+(t>=66)],e[t],int(t>=66)) for t in range(33,99)]
    zero=next([i+33,j+33] for i,x in enumerate(pairs) for j,y in enumerate(pairs) if x[0]==y[0] and x[1]!=y[1])
    branches={a:eliminate(pairs,a) for a in range(1,83)}
    live=[a for a,(s,f) in branches.items() if s=='open']
    assert live==[76];fixed=branches[76][1]
    prior=json.loads(files[1].read_bytes())['results'][0]
    assert fixed=={int(k):v for k,v in prior['fixed'].items()}
    assert len(set(prior['full']))==83 and all(prior['full'][b]==(76*prior['full'][a]+z)%83 for a,b,z in pairs)
    ds={i:(fixed[two[i+35]]-fixed[two[i]])%83 for i in range(39,71) if two[i] in fixed and two[i+35] in fixed}
    # Count of special steps in a sliding length-35 window changes by at
    # most one per cell. The affine scale and cut difference are both free.
    allowed=[k for k in range(1,83) if all(bounded_residue((ds[j]-ds[i])*pow(k,-1,83))<=j-i for i,j in itertools.combinations(ds,2))]
    assert not allowed and ds[67]-ds[66]==33 and (ds[57]-ds[54])%83==2
    assert all(bounded_residue(2*pow(k,-1,83))==10 for k in (33,50))
    footprints={}
    for s in range(1,83):
        reads={(s*fixed[c]+t)%83 for t,c in enumerate(e) if c in fixed}
        reads|={(76*s*fixed[c]-1+t+(s-1)*(t>67))%83 for t,c in enumerate(w) if c in fixed}
        footprints[s]=len(reads)
    print(Counter(v[0] for v in branches.values()),zero,ds,min(footprints.values()),flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(zero_jump_conflict_e5_coordinates=zero,slope_status={a:v[0] for a,v in branches.items()},fixed_master_coordinates=fixed,e2_differences=ds,surviving_two_cut_multipliers=allowed,ordinary_clock_full_pair_head_lower_bounds=footprints,coords='All raw positions zero-based header-inclusive. West insertion at raw67, 66 equal input pairs E5[33:99) against W4[34:67)+[68:101). E2 uses assumed input equalities at raw54,57,66,67 and each +35. Master affine starts, arbitrary panel phases, two arbitrary cuts on 83 positions selected by common plaintext-to-cut function, any trigger counts. West normalized jump to1 and pre-gap intercept to0 if a!=1. Fixed numeric master coordinates are only in that gauge. West head-footprint bound separately assumes +1 ordinary throughout both full panels except West insertion. All target exposed.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
