"""Exact bounded affine and unrestricted abelian checks on a frozen source."""
import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path
import numpy as np
from flint import fmpz_mat
from class_source_meeting import ROOT,case_data


def intervals(raw,text):
    found=[]
    for p,row in raw.items():
        last={}
        for j,c in enumerate(row):
            if c in last:
                i=last[c]
                found.append((text[p][i],tuple(text[p][i:j]),text[p][j],p,i,j))
            last[c]=j
    return found


def affine(raw,text,a):
    letters=sorted(set(itertools.chain.from_iterable(text.values())))
    n=len(letters)
    ix={c:i for i,c in enumerate(letters)}
    eq=[]
    for p,row in raw.items():
        accum=np.zeros(n,dtype=int)
        inv=1
        last={}
        for j,c in enumerate(row):
            x=ix[text[p][j]]
            expr=np.zeros(2*n,dtype=int)
            expr[x]=inv
            expr[n:]=-accum
            if c in last:
                eq.append((expr-last[c])%83)
            last[c]=expr
            inv=inv*pow(a,-1,83)%83
            accum[x]=(accum[x]+inv)%83
    m=np.array(eq)
    rank=0
    pivots=[]
    for col in range(2*n):
        choices=np.flatnonzero(m[rank:,col])
        if not len(choices):
            continue
        i=rank+choices[0]
        m[[i,rank]]=m[[rank,i]]
        m[rank]=(m[rank]*pow(int(m[rank,col]),-1,83))%83
        pivot=m[rank].copy()
        m=(m-m[:,col,None]*pivot)%83
        m[rank]=pivot
        pivots.append(col)
        rank+=1
    free=sorted(set(range(2*n))-set(pivots))
    basis=np.zeros((2*n,len(free)),dtype=int)
    basis[free]=np.eye(len(free),dtype=int)
    basis[pivots]=(-m[:rank,free])%83
    assert not (np.array(eq)@basis%83).any()
    groups=defaultdict(list)
    for c in letters:
        groups[tuple(basis[ix[c]])].append(c)
    return dict(nullity=len(free),forced_collisions=[v for v in groups.values() if len(v)>1])


def abelian(raw,text):
    rel=intervals(raw,text)
    letters=sorted(set(itertools.chain.from_iterable(text.values())))
    # A return transports its start head to its end head, in the same orbit.
    orbit={c:{c} for c in letters}
    for x,_,y,*_ in rel:
        joined=orbit[x]|orbit[y]
        for c in joined:
            orbit[c]=joined
    out=[]
    for component in sorted({tuple(sorted(v)) for v in orbit.values()}):
        if len(component)<2:
            continue
        selected=[r for r in rel if r[0] in component]
        chars=sorted({c for _,w,*_ in selected for c in w})
        # Fix the origin at the first head. Every relation is integral and
        # works in any abelian group, including a quotient by a stabilizer.
        dim=len(component)-1+len(chars)
        rows=[]
        for x,w,y,*_ in selected:
            coeff=[0]*dim
            for h,s in [(x,-1),(y,1)]:
                if h!=component[0]:
                    coeff[component.index(h)-1]+=s
            for c in w:
                coeff[len(component)-1+chars.index(c)]-=1
            rows.append(coeff)
        # Incremental row Hermite bases keep exact intermediate integers small.
        basis=[]
        for i in range(0,len(rows),12):
            reduced=fmpz_mat(basis+rows[i:i+12]).hnf()
            basis=[[int(x) for x in row] for row in reduced.tolist() if any(row)]
            if len(basis)==dim and all(basis[j][j]==1 for j in range(dim)):
                break
        standard={tuple(r) for r in basis}
        forced=[h for j,h in enumerate(component[1:]) if tuple(int(i==j) for i in range(dim)) in standard]
        out.append(dict(component=component,dimension=dim,rank=len(basis),forced_equal_origin=forced))
    return out


def plant():
    rng=random.Random(1377)
    letters=list('abcdefghijkl')
    heads=rng.sample(range(83),len(letters))
    b=rng.choices(range(83),k=len(letters))
    raw={}
    text={}
    for p in range(6):
        deck=rng.sample(range(83),83)
        raw[p]=[]
        text[p]=rng.choices(letters,k=110)
        for c in text[p]:
            i=letters.index(c)
            raw[p].append(deck[heads[i]])
            nxt=[None]*83
            for u,v in enumerate(deck):
                nxt[(7*u+b[i])%83]=v
            deck=nxt
    assert [a for a in range(1,83) if not affine(raw,text,a)['forced_collisions']]==[7]
    # A genuinely noncyclic abelian action: translations on Z5 x Z5.
    points=list(itertools.product(range(5),repeat=2))
    heads=dict(zip(letters,rng.sample(points,len(letters))))
    steps={c:rng.choice(points) for c in letters}
    for panel,words in text.items():
        deck=rng.sample(range(25),25)
        raw[panel]=[]
        u=v=0
        for c in words:
            x,y=heads[c]
            raw[panel].append(deck[5*((x-u)%5)+(y-v)%5])
            dx,dy=steps[c]
            u,v=(u+dx)%5,(v+dy)%5
    assert not any(r['forced_equal_origin'] for r in abelian(raw,text))


def compact(rel):
    # Only compose transports within the orbit certified by these very rows.
    letters=sorted({c for x,w,y,*_ in rel for c in (x,*w,y)})
    by_head={c:{c} for c in letters}
    for x,w,y,*_ in rel:
        joined=by_head[x]|by_head[y]
        for c in joined:
            by_head[c]=joined
    for component in sorted({tuple(sorted(v)) for v in by_head.values()},key=lambda v:(-len(v),v)):
        if len(component)<2:
            continue
        use=[r for r in rel if r[0] in component]
        cols=len(component)+len(letters)
        rows=[]
        for x,w,y,*_ in use:
            v=[0]*cols
            v[component.index(x)]-=1
            v[component.index(y)]+=1
            for c in w:
                v[len(component)+letters.index(c)]-=1
            rows.append(v)
        h,t=fmpz_mat(rows).hnf(transform=True)
        for row,weights in zip(h.tolist(),t.tolist()):
            nz=[i for i,x in enumerate(row) if x]
            if len(nz)==2 and max(nz)<len(component) and {int(row[i]) for i in nz}=={1,-1}:
                terms=[dict(coefficient=int(a),panel=p,start=i+2,end=j+2,word=''.join(w),first=x,last=y)
                       for a,(x,w,y,p,i,j) in zip(weights,use) if a]
                reconstructed=[sum(int(weights[i])*rows[i][j] for i in range(len(rows))) for j in range(cols)]
                assert reconstructed==row
                return dict(heads=[component[i] for i in nz],terms=terms,orbit_paths=len(use))
    return None


def short_certificate(raw,text):
    ordered=sorted(intervals(raw,text),key=lambda r:len(r[1]))
    for count in range(8,len(ordered)+8,8):
        used=ordered[:count]
        if compact(used):
            break
    else:
        return None
    for r in used[::-1]:
        trial=[v for v in used if v!=r]
        if compact(trial):
            used=trial
    cert=compact(used)
    cert['orbit_witnesses']=[(p,i+2,j+2) for _,_,_,p,i,j in used]
    return cert


if __name__=='__main__':
    plant()
    path=ROOT/'data/corpus.json'
    src=ROOT/'experiments/inverse_successor_head/result.json'
    ctrl=ROOT/'experiments/omission_actual/inputs.json'
    real=json.loads(path.read_text())['full']
    control=dict(zip(real,next(c['full'] for c in json.loads(ctrl.read_text())['cases'] if c['name']=='control')))
    reports={}
    for case in json.loads(src.read_text(encoding='utf8'))['cases']:
        if case['profile']!='printable':
            continue
        raw={p:r[2:] for p,r in (real if case['name']=='actual' else control).items()}
        pt=case_data(raw,case)
        sweep={a:affine(raw,pt,a) for a in range(1,83)}
        ab=abelian(raw,pt)
        print(case['name'],[a for a,r in sweep.items() if not r['forced_collisions']],ab,flush=True)
        reports[case['name']]=dict(affine=sweep,abelian=ab,short_certificate=short_certificate(raw,pt))
        print(reports[case['name']]['short_certificate'],flush=True)
    out=dict(reports=reports,coordinates='raw2:end, private panel starts, frozen N318 printable assignment',
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,src,ctrl,Path(__file__),Path(__file__).with_name('class_source_meeting.py')]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
