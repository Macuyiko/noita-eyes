"""Test published Hermetic passage assignments under arbitrary private deck charts."""
import hashlib
import json
from pathlib import Path

import numpy as np
from source_wheel import ROOT, abelian, plant, compact, intervals, short_certificate

MEAD = 'There is no Good that can be got from objects in the world. For all the things that fall beneath the eye are image-things and pictures as it were;'
WAITE = 'Sublime that which is the lowest, and make that which is the highest, the lowest.'


def nullspace(rows):
    mat=np.array(rows,dtype=int)%83
    piv=[]
    for col in range(mat.shape[1]):
        r=len(piv)
        nz=np.flatnonzero(mat[r:,col])
        if not len(nz):
            continue
        k=r+nz[0]
        mat[[r,k]]=mat[[k,r]]
        v=mat[r]*pow(int(mat[r,col]),-1,83)%83
        mat=(mat-mat[:,col,None]*v)%83
        mat[r]=v
        piv.append(col)
    free=sorted(set(range(mat.shape[1]))-set(piv))
    basis=np.zeros((mat.shape[1],len(free)),dtype=int)
    basis[free]=np.eye(len(free),dtype=int)
    basis[piv]=-mat[:len(piv),free]%83
    assert not (np.array(rows)@basis%83).any()
    return basis


def chart(raw,pt,slope):
    alphabet=sorted(set(''.join(pt.values())))
    idx={c:i for i,c in enumerate(alphabet)}
    n=len(idx)
    exprs=[np.eye(2*n,dtype=int)[:n]]
    eq=[]
    for panel,body in raw.items():
        labels={}
        accum=np.zeros(n,dtype=int)
        inv=1
        for c,label in zip(pt[panel],body,strict=True):
            x=idx[c]
            v=np.zeros(2*n,dtype=int)
            v[x]=inv
            v[n:]=-accum
            if label in labels:
                eq.append(v-labels[label])
            labels[label]=v
            inv=inv*pow(slope,-1,83)%83
            accum[x]=(accum[x]+inv)%83
        exprs.append(np.stack(list(labels.values())))
    basis=nullspace(eq)
    forms=[mat@basis%83 for mat in exprs]
    if any(len(np.unique(g,axis=0))!=len(g) for g in forms):
        return 'impossible',None
    # Normalize the first two distinct read heads to 0,1 to remove the affine
    # gauge. Enumerate all normalized solutions if at most two dimensions remain.
    h=forms[0][:2]
    aux=np.column_stack([h,[0,1]])
    rank=0
    pivots=[]
    for col in range(basis.shape[1]):
        nz=np.flatnonzero(aux[rank:,col])
        if len(nz):
            k=rank+nz[0]
            aux[[rank,k]]=aux[[k,rank]]
            v=aux[rank]*pow(int(aux[rank,col]),-1,83)%83
            aux=(aux-aux[:,col,None]*v)%83
            aux[rank]=v
            pivots.append(col)
            rank+=1
    assert rank==2
    free=sorted(set(range(basis.shape[1]))-set(pivots))
    if len(free)>2:
        if slope!=2:
            return 'open',len(free)
        # At one preselected slope try to exhibit a full physical deck using
        # only equality-preserving basis moves. Failure leaves that slope open.
        rng=np.random.default_rng(1402)
        differences=np.concatenate([g[i]-g[:i] for g in forms for i in range(1,len(g))])%83
        choices=np.arange(83)
        for restart in range(12):
            v=rng.integers(0,83,basis.shape[1])
            for step in range(100):
                residues=differences@v%83
                if np.all(residues):
                    key=(basis@v%83).tolist()
                    replay(raw,pt,slope,key)
                    return 'fits',key
                cols=rng.permutation(len(v))
                best=len(residues)+1
                for col in cols:
                    d=differences[:,col]
                    active=d!=0
                    invs=np.array([0]+[pow(i,-1,83) for i in range(1,83)])
                    excluded=(-residues[active]*invs[d[active]])%83
                    scores=np.bincount(excluded,minlength=83)+np.count_nonzero((~active)&(residues==0))
                    scores[0]=len(residues)+1
                    score=scores.min()
                    if score<best:
                        best=score
                        move=col,rng.choice(choices[scores==score])
                v[move[0]]=(v[move[0]]+move[1])%83
                if step%10==9:
                    col=rng.integers(len(v))
                    v[col]=rng.integers(83)
        return 'open',len(free)
    import itertools
    for values in itertools.product(range(83),repeat=len(free)):
        v=np.zeros(basis.shape[1],dtype=int)
        v[free]=values
        v[pivots]=(aux[:,-1]-aux[:,free]@v[free])%83
        if all(len(set(g@v%83))==len(g) for g in forms):
            return 'fits',(basis@v%83).tolist()
    return 'impossible',None


def replay(raw,pt,slope,key):
    alphabet=sorted(set(''.join(pt.values())))
    heads,offsets=np.array_split(np.array(key),2)
    assert len(set(heads))==len(heads)
    for p,body in raw.items():
        at=np.arange(83)
        deck={}
        for x,c in zip(pt[p],body,strict=True):
            i=alphabet.index(x)
            source=int(at[heads[i]])
            assert deck.setdefault(source,c)==c
            nxt=np.empty_like(at)
            nxt[(np.arange(83)*slope+offsets[i])%83]=at
            at=nxt
        assert len(set(deck.values()))==len(deck)
        unused=iter(sorted(set(range(83))-set(deck.values())))
        physical=np.array([deck[s] if s in deck else next(unused) for s in range(83)])
        for x,c in zip(pt[p],body,strict=True):
            i=alphabet.index(x)
            assert physical[heads[i]]==c
            nxt=np.empty_like(physical)
            nxt[(np.arange(83)*slope+offsets[i])%83]=physical
            physical=nxt


def main():
    plant()
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    pts={'E4':MEAD.replace(' ',''),'E1':WAITE.replace(' ',''),'E2':WAITE}
    starts={'E4':1,'E1':32,'E2':37}
    full={k:data[k][starts[k]:] for k in pts}
    assert all(len(full[k])==len(pts[k]) for k in pts)
    report={}
    for panels in [('E4',),('E1',),('E2',),('E4','E1'),('E4','E2')]:
        words={k:pts[k] for k in panels}
        for control in [False,True]:
            raw={k:(full[k][7:]+full[k][:7] if control else full[k]) for k in panels}
            ab=abelian(raw,words)
            sweep={a:chart(raw,words,a) for a in range(1,83)}
            case='-'.join(panels)+('-rotated' if control else '')
            report[case]=dict(abelian=ab,sweep=sweep)
            print(case,[(len(x['component']),x['rank'],x['dimension'],len(x['forced_equal_origin'])) for x in ab],
                  {s:sum(r[0]==s for r in sweep.values()) for s in ['fits','open','impossible']},flush=True)
    # A physical positive at the same bounded search entry point as the target.
    rng=np.random.default_rng(1402)
    planted={'P':'abcabcabccbaabc'*9}
    deck=rng.permutation(83)
    obs=[]
    for c in planted['P']:
        i='abc'.index(c)
        obs.append(int(deck[[3,40,68][i]]))
        new=np.empty_like(deck)
        new[(2*np.arange(83)+[17,28,55][i])%83]=deck
        deck=new
    status,key=chart({'P':obs},planted,2)
    assert status=='fits'
    replay({'P':obs},planted,2,key)
    for depth in range(20,len(pts['E4'])+1):
        words={'E4':pts['E4'][:depth]}
        raw={'E4':full['E4'][:depth]}
        if compact(intervals(raw,words)):
            break
    cert=short_certificate(raw,words)
    assert cert
    for term in cert['terms']:
        # N1377's helper encodes coordinates with origin raw2. E4 starts at raw1.
        term['start']-=1
        term['end']-=1
        assert data['E4'][term['start']]==data['E4'][term['end']]
        assert term['word']==pts['E4'][term['start']-1:term['end']-1]
    cert['orbit_witnesses']=[(p,i-1,j-1) for p,i,j in cert['orbit_witnesses']]
    print('E4 certificate at depth',depth,cert['heads'],len(cert['terms']),flush=True)
    files=[cp,Path(__file__).resolve(),Path(__file__).with_name('source_wheel.py').resolve()]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(raw_starts=starts,abelian_certificate=cert,certificate_prefix_length=depth,plaintext=pts,
        exposure='retrospective',normalize='case and punctuation retained; E2 retains spaces',results=report,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':
    main()
