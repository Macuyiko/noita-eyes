"""Minimum number of exceptional read heads for the N1407 upper-trio opening."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from numba import njit
from bank_excursion_join import ROOT,assign,build,domain


@njit
def pinned(d,labels,orig,labels_at,banks,markers):
    scratch=d.copy()
    for j in range(len(banks)):
        lab=labels_at[j]
        saved=scratch[lab].copy()
        scratch[lab,:]=False
        for h in markers:
            if h//20==banks[j]:
                z=orig[j,h%20]
                scratch[lab,z]=saved[z]
        if not np.any(scratch[lab]):
            return False,np.full(83,-1)
    return assign(scratch,labels)


def pins(s,a,rows):
    deck=np.arange(83)
    hits=[]
    for t,bank in enumerate(a):
        if bank:
            hits.append((bank,s[t],deck[20*bank:20*(bank+1)].copy()))
        deck=deck[np.argsort(rows[bank])]
    return hits


@njit
def choose(d,labels,orig,at,banks,m):
    for i in range(20,40):
        for j in range(i,60):
            if m==3 and j<40:
                continue
            if m==1 and i!=j:
                break
            ok,slots=pinned(d,labels,orig,at,banks,np.array([i,j]))
            if ok:
                return True,slots
    return False,np.full(83,-1)


def solve(data,rows,n,m):
    seqs=[np.asarray(data[p][1:n+1]) for p in ('E1','W1','E2')]
    assert len({tuple(s[:24]) for s in seqs})==1
    labels=np.unique(seqs)
    opening=seqs[0][:24]
    assert not assign(domain(opening,np.zeros(24,np.int64),rows),np.unique(opening))[0]
    for k in (1,2):
        for times in itertools.combinations(range(24),k):
            for extra in ([()] if k==1 else [(1,),(2,)]):
                base=np.zeros(n,np.int64)
                base[list(times)]=(1,*extra)
                if not assign(domain(opening,base[:24],rows),np.unique(opening))[0]:
                    continue
                acts=[base]
                if k==1:
                    for t,bank in itertools.product(range(24,n),(1,2) if m>=2 else (1,)):
                        a=base.copy()
                        a[t]=bank
                        acts.append(a)
                options=[]
                for s in seqs:
                    local=[]
                    for a in acts:
                        d=domain(s,a,rows)
                        if assign(d,np.unique(s))[0]:
                            local.append((a,d,pins(s,a,rows)))
                    if not local:
                        break
                    options.append(local)
                if len(options)!=3:
                    continue
                for a,b in itertools.product(*options[:2]):
                    dab=a[1]&b[1]
                    if not assign(dab,labels)[0]:
                        continue
                    for c in options[2]:
                        d=dab&c[1]
                        if not assign(d,labels)[0]:
                            continue
                        events=a[2]+b[2]+c[2]
                        banks,at,orig=map(np.array,zip(*events))
                        ok,slots=choose(d,labels,orig,at,banks,m)
                        if not ok:
                            continue
                        deck=np.full(83,-1)
                        deck[slots[labels]]=labels
                        deck[deck<0]=sorted(set(range(83))-set(labels))
                        result=[]
                        for seq,choice in zip(seqs,(a,b,c)):
                            cur=deck.copy()
                            heads=[]
                            for label,bank in zip(seq,choice[0]):
                                h=int(np.flatnonzero(cur==label)[0])
                                assert h//20==bank
                                heads.append(h)
                                cur=cur[np.argsort(rows[bank])]
                            assert sum(x>=20 for x in heads)<=2
                            result.append(heads)
                        assert len({x for hs in result for x in hs if x>=20})<=m
                        return dict(deck=deck.tolist(),heads=result)
    return None


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    results={}
    for m in (1,2,3):
        lo,hi=23,42
        report={}
        while lo+1<hi:
            n=(lo+hi)//2
            ans=solve(data,rows,n,m)
            report[n]=ans
            print(m,n,ans is not None,flush=True)
            if ans:
                lo=n
            else:
                hi=n
        # Independently run the first failure, including if it is the N1407 bound.
        assert solve(data,rows,hi,m) is None
        results[m]=dict(last_fit=lo,first_failure=hi,tests=report)
    me=Path(__file__).resolve()
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [me,cp,me.with_name('bank_excursion_join.py'),me.with_name('bank_excursions.py'),me.with_name('class_return_capacity.py')]}
    me.with_suffix('.json').write_text(json.dumps(dict(results=results,policies={1:'one marker',2:'two unrestricted markers',3:'one marker in each auxiliary bank'},coords='raw[1:n+1) on E1/W1/E2 with common reset; retrospective',
        key_sha256=hashlib.sha256(json.dumps([cls,rows.tolist()]).encode()).hexdigest(),hashes=hashes)))
