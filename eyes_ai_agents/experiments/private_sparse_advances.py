"""Minimum number of deviations from a common wheel advance on the raw timeline."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
from private_phase_joint import equations,basis
from private_period_clock import edges,analyze,pack,P,INV

HERE=Path(__file__).resolve().parent

def projected_rows(a,g,chosen):
    # Row operations on full equations, pivoting only inside the chosen support.
    m=a.copy()
    residual=g.copy()
    rank=0
    checks=[]
    for col in chosen:
        nz=np.flatnonzero(m[rank:,col])
        if not len(nz):continue
        row=rank+int(nz[0])
        m[[rank,row]]=m[[row,rank]]
        ref=m[rank]*INV[m[rank,col]]%P
        m=(m-m[:,col,None]*ref)%P
        m[rank]=ref
        residual=(residual-residual[:,col,None]*ref)%P
        rank+=1
    for row in m[:rank]:
        inside=np.flatnonzero(row[chosen])
        if len(inside)==1:
            i=chosen[inside[0]]
            checks.append(tuple(-(j+1) if j==i else j+1 for j in np.flatnonzero(row)))
    for row in residual:
        if not np.any(row[chosen]):
            checks.append(tuple(np.flatnonzero(row)+1))
    return checks

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    windows=json.loads(prior.read_bytes())['registered']
    links=edges(data,windows)
    n=max(map(len,data.values()))-1
    a,g=equations(links,n)
    assert np.all(a.sum(axis=1)%P==0)
    neutral=g[g.sum(axis=1)%P==0]
    b,parts,collision=analyze(links,n)
    assert collision is None
    free=sorted(set(range(n))-set(__import__('stutter_common_slope').reduce_rows(a.copy(),INV,P)))
    assert np.array_equal(b[free],np.eye(len(free),dtype=int))

    # Directions in which neither cycle equations nor card separation change
    # can be held at baseline when deriving a lower bound. Witnesses are replayed.
    active=np.flatnonzero(np.any(np.vstack((a,g))!=0,axis=0)).tolist()
    clauses={tuple(int(i+1) for i in np.flatnonzero(row)) for row in neutral}
    for row in a:
        ids=np.flatnonzero(row)
        for i in ids:
            clauses.add(tuple(int(-(j+1) if j==i else j+1) for j in ids))
    gen=np.random.default_rng(1679);rng=random.Random(1679)
    records=[];witness=None;nodes=0
    for k in range(0,20):
        enc=CardEnc.atmost([i+1 for i in active],bound=k,top_id=n,encoding=EncType.seqcounter)
        attempts=0;skips=0
        with Cadical195(bootstrap_with=enc.clauses+sorted(clauses)) as sol:
            while nodes<20000 and sol.solve():
                model=set(sol.get_model())
                support=[i for i in active if i+1 in model]
                nodes+=1;attempts+=1
                learned=projected_rows(a,neutral,support)
                if learned:
                    for clause in sorted(set(learned)):
                        clause=tuple(map(int,clause))
                        assert not any(lit in model for lit in clause)
                        sol.add_clause(clause);clauses.add(clause)
                    continue
                # Allow baseline as well as independent deviations. Sample only
                # to construct a positive key; a missed support stays unresolved.
                projected=basis(a[:,support],len(support))
                directions=gen.integers(P,size=(projected.shape[1],8192))
                deviations=projected@directions%P
                offsets=gen.integers(P,size=8192)
                for start in range(0,len(offsets),256):
                    ds=deviations[:,start:start+256];base=offsets[start:start+256]
                    good=np.flatnonzero(np.all((g[:,support]@ds+g.sum(axis=1)[:,None]*base)%P!=0,axis=0))
                    for j in good[:24]:
                        steps=np.full(n,base[j],dtype=np.int64)
                        steps[support]=(steps[support]+ds[:,j])%P
                        key=pack(data,parts,steps.tolist(),steps[free],rng)
                        if key:
                            assert all(key['decoded'][p][t]==key['decoded'][q][s] for (p,c),t,(q,f),s in links)
                            witness=dict(base=int(base[j]),exceptions=[(int(i),int(steps[i])) for i in np.flatnonzero(steps!=base[j])],key=key)
                            break
                    if witness:break
                if witness:break
                sol.add_clause([-(i+1) for i in support])
                skips+=1
        status='replay' if witness else 'capped' if nodes>=20000 else 'unknown' if skips else 'excluded'
        records.append(dict(k=k,status=status,supports=attempts,missed=skips,clauses=len(clauses)))
        print(records[-1],flush=True)
        if witness or nodes>=20000:break
    # Positive oracle for the support-separation step: genuine planted sparse
    # vectors may never falsify a learned clause when equations and inequalities hold.
    for _ in range(200):
        dim=10; chosen=sorted(rng.sample(range(dim),rng.randrange(1,6)))
        x=np.zeros(dim,np.int64);x[chosen]=gen.integers(1,P,size=len(chosen))
        mat=gen.integers(P,size=(6,dim));j=chosen[0]
        mat[:,j]=(mat[:,j]-(mat@x)*INV[x[j]])%P
        neq=gen.integers(P,size=(8,dim));neq=neq[(neq@x)%P!=0]
        assert not projected_rows(mat,neq,chosen)
        sub=sorted(rng.sample(range(dim),rng.randrange(dim+1)))
        for clause in projected_rows(mat,neq,sub):
            assert any((abs(l)-1 in chosen)==(l>0) for l in clause)
    out=dict(records=records,witness=witness,active=active,neutral_forms=len(neutral),
             scope='Shared advance indexed by raw time, arbitrary private decks, nine N1674 plaintext ties and literal openings, full exposed corpus, no universal guard, no head cap.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_period_clock.py',HERE/'private_phase_joint.py')})
    if witness:out['key_sha256']=hashlib.sha256(json.dumps(witness,sort_keys=True).encode()).hexdigest()
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    if witness:print(witness['base'],witness['exceptions'],witness['key']['K'])
if __name__=='__main__':main()
