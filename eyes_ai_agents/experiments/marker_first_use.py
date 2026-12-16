"""Joint first-use bank inventories and sparse upper opening on all-panel reset."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from numba import njit
from bank_marker_heads import ROOT,assign,build,domain,pins,pinned


def inventories(data):
    bodies=[s[1:] for s in data.values()]
    out={}
    for x in range(83):
        prohibited=set()
        for s in bodies:
            prohibited.update(s[:s.index(x)] if x in s else s)
        out[x]=set(range(83))-prohibited
    return out


def initial(data,v,x,y,rows):
    allowed=np.ones((83,83),dtype=bool)
    for marker,bank in [(x,1),(y,2)]:
        allowed[list(set(range(83))-v[marker]),20*bank:20*bank+20]=False
        allowed[marker,:20*bank]=False
        allowed[marker,20*bank+20:]=False
    for s in data.values():
        segment=[]
        for z in s[1:]:
            if z in (x,y):
                break
            segment.append(z)
        allowed&=domain(np.array(segment,dtype=np.int64),np.zeros(len(segment),np.int64),rows)
    return allowed


@njit
def choose(d,orig,at,banks,x,y):
    labels=np.arange(83)
    for h in range(20,40):
        if not d[x,h]:
            continue
        for j in range(40,60):
            if not d[y,j]:
                continue
            new=d.copy()
            new[x,:]=False
            new[x,h]=True
            new[y,:]=False
            new[y,j]=True
            ok,slots=pinned(new,labels,orig,at,banks,np.array([h,j]))
            if ok:
                return slots,h,j
    return np.full(83,-1),-1,-1


def candidate_actions(s,x,y):
    n=len(s)
    known=[]
    for k,z in [(1,x),(2,y)]:
        ix=np.flatnonzero(s==z)
        if len(ix):
            known.append((int(ix[0]),k))
    a=np.zeros(n,np.int64)
    for t,k in known:
        a[t]=k
    yield a
    if len(known)==1:
        t,k=known[0]
        for u in range(t+1,n):
            b=a.copy()
            b[u]=k
            yield b


def solve(data,rows,allowed,x,y,n,panels):
    opts=[]
    for p in panels:
        s=np.array(data[p][1:n+1])
        candidates=[]
        for a in candidate_actions(s,x,y):
            d=domain(s,a,rows)&allowed
            if assign(d,np.arange(83))[0]:
                candidates.append((a,d,pins(s,a,rows)))
        if not candidates:
            return None
        opts.append(candidates)

    def visit(i,d,events,actions):
        if i==len(panels):
            if events:
                banks,at,orig=map(np.array,zip(*events))
            else:
                banks=at=np.empty(0,dtype=np.int64)
                orig=np.empty((0,20),dtype=np.int64)
            slots,h,j=choose(d,orig,at,banks,x,y)
            if h<0:
                return None
            deck=np.argsort(slots)
            assert deck[h]==x and deck[j]==y
            for p,sched in zip(panels,actions):
                cur=deck.copy()
                for a,z in zip(sched,data[p][1:n+1],strict=True):
                    head=int(np.flatnonzero(cur==z)[0])
                    assert head<20 or head in (h,j)
                    assert head//20==a
                    cur=cur[np.argsort(rows[a])]
            return dict(deck=deck.tolist(),markers=[h,j],actions=[a.tolist() for a in actions])
        for a,v,pins_here in opts[i]:
            new=d&v
            if assign(new,np.arange(83))[0]:
                fit=visit(i+1,new,events+pins_here,actions+[a])
                if fit:
                    return fit
        return None
    return visit(0,allowed,[],[])


def main():
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    v=inventories(data)
    eligible=[x for x in v if len(v[x])>=20]
    print('eligible',[(x,len(v[x])) for x in eligible])
    bases={}
    for x,y in itertools.combinations(eligible,2):
        d=initial(data,v,x,y,rows)
        if assign(d,np.arange(83))[0]:
            bases[x,y]=d
    print('first-use feasible',list(bases))
    result={}
    for name,panels in [('trio',['E1','W1','E2']),('all',list(data))]:
        fits={}
        for (x,y),d in bases.items():
            lo,hi=0,43
            best=None
            while lo+1<hi:
                n=(lo+hi)//2
                trial=solve(data,rows,d,x,y,n,panels)
                if trial:
                    lo,best=n,trial
                else:
                    hi=n
            fits[f'{x},{y}']=dict(depth=lo,witness=best)
        result[name]=fits
        print(name,{k:v['depth'] for k,v in fits.items()},flush=True)
    me=Path(__file__).resolve()
    out=dict(inventories={x:sorted(v[x]) for x in eligible},first_pairs=list(bases),results=result,
        coordinates='common raw1 reset, prefix through raw depth inclusive; full suffix used for first-use constraints; retrospective',
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me,me.with_name('bank_marker_heads.py'),me.with_name('bank_excursion_join.py'),me.with_name('class_return_capacity.py')]})
    me.with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
