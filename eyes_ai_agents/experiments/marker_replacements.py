"""Suffix first-use inventories after each marker replacement, without a frequency cap."""
import hashlib
import itertools
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from marker_first_use import ROOT,build,assign,inventories,initial,choose


from numba import njit


@njit
def possible_lanes(d,banks,at,orig):
    choices=np.zeros((2,20,83),np.int64)-1
    good=np.ones((2,20),np.bool_)
    for bank in (1,2):
        for lane in range(20):
            inverse=np.full(83,-1)
            v=choices[bank-1,lane]
            for j in range(len(at)):
                if banks[j]!=bank:
                    continue
                c=at[j]
                h=orig[j,lane]
                if not d[c,h] or (v[c]>=0 and v[c]!=h) or (inverse[h]>=0 and inverse[h]!=c):
                    good[bank-1,lane]=False
                    break
                v[c]=h
                inverse[h]=c
    return good[0].any() and good[1].any()


def search(bodies,rows,depth,pairs,limit=150000):
    n=len(bodies)
    labels=np.arange(83)
    counters=[0,0]
    @lru_cache(None)
    def eligible(group,t):
        v=inventories({p:[-1]+bodies[p][t:] for p in group})
        return {x:np.array(sorted(set(range(83))-s),dtype=int) for x,s in v.items() if len(s)>=20}

    def visit(tasks,d,pins):
        counters[0]+=1
        if counters[0]>limit:
            raise TimeoutError
        if not tasks:
            banks,at,orig=map(np.array,zip(*pins))
            slots,h,j=choose(d,orig,at,banks,pins[0][1],pins[1][1])
            if h>=0:
                return dict(deck=np.argsort(slots).tolist(),markers=[h,j])
            return None
        tasks=sorted(tasks,key=lambda task:(int(task[3] is None)+int(task[4] is None),-len(task[0]),task[1]))
        (group,t,chart,b,c),*rest=tasks
        forb=eligible(group,t)
        bs=forb if b is None else (b,)
        cs=forb if c is None else (c,)
        # Marker heads have fixed lanes in all charts; remember the bank in
        # which each label must reside and check the common lanes at leaves.
        for x,y in itertools.product(bs,cs):
            if x==y or x not in forb or y not in forb:
                continue
            new=d.copy()
            extra=[]
            for z,k in ((x,1),(y,2)):
                bank=chart[20*k:20*(k+1)]
                new[np.ix_(forb[z],bank)]=False
                mask=np.zeros(83,dtype=bool)
                mask[bank]=True
                new[z]&=mask
                extra.append((k,z,bank))
            if not assign(new,labels)[0]:
                continue
            paths=[]
            if t<depth:
                buckets=[[],[],[]]
                for p in group:
                    z=bodies[p][t]
                    a=1 if z==x else 2 if z==y else 0
                    mask=np.zeros(83,dtype=bool)
                    mask[chart[20*a:20*(a+1)]]=True
                    new[z]&=mask
                    buckets[a].append(p)
                if not assign(new,labels)[0]:
                    continue
                for a,g in enumerate(buckets):
                    if g:
                        after=chart[np.argsort(rows[a])]
                        paths.append((tuple(g),t+1,after,None if a==1 else x,None if a==2 else y))
            bank_ids,at,orig=map(np.array,zip(*(pins+extra)))
            if not possible_lanes(new,bank_ids,at,orig):
                continue
            counters[1]+=1
            result=visit(rest+paths,new,pins+extra)
            if result:
                return result
        return None

    output={}
    for x,y in pairs:
        counters[0]=0
        counters[1]=0
        by_name={i:[-1]+s for i,s in enumerate(bodies)}
        start=initial(by_name,inventories(by_name),x,y,rows)
        try:
            fit=visit([(tuple(range(n)),0,np.arange(83),x,y)],start,[])
            status='fit' if fit else 'impossible'
        except TimeoutError:
            fit=None
            status='unknown'
        if fit:
            for body in bodies:
                chart=np.array(fit['deck'])
                for z in body[:depth]:
                    h=int(np.flatnonzero(chart==z)[0])
                    assert h<20 or h in fit['markers']
                    chart=chart[np.argsort(rows[h//20])]
        output[f'{x},{y}']=dict(status=status,nodes=counters[0],fit=fit)
    return output


if __name__=='__main__':
    rows,cls=build(83,[20]*3)
    rows=np.asarray(rows)
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    src=ROOT/'experiments/marker_first_use.json'
    pairs=json.loads(src.read_text())['first_pairs']
    bodies=[s[1:] for s in data.values()]
    rng=np.random.default_rng(1408)
    deck=rng.permutation(83)
    markers=[23,48]
    paths=[]
    for body in bodies:
        chart=deck.copy()
        path=[]
        for t in range(len(body)):
            h=markers[t] if t<2 else int(rng.choice([*range(20),*markers]))
            path.append(int(chart[h]))
            chart=chart[np.argsort(rows[h//20])]
        paths.append(path)
    plantpair=(int(deck[23]),int(deck[48]))
    control=search(paths,rows,2,[plantpair])
    assert next(iter(control.values()))['status']=='fit'
    reports={}
    alive=pairs
    for depth in [1,2,3,5,8,12,13,14,16,20]:
        if not alive:
            break
        r=search(bodies,rows,depth,alive,20000)
        reports[depth]=r
        alive=[tuple(map(int,k.split(','))) for k,v in r.items() if v['status']!='impossible']
        print(depth,[(k,v['status'],v['nodes']) for k,v in r.items()],flush=True)
        if any(v['status']=='unknown' for v in r.values()):
            break
    me=Path(__file__).resolve()
    out=dict(reports=reports,plant=control,seed=1408,coords='depth is number of raw body cells read, [1:depth+1); inventory uses full exposed suffix',
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,src,me,me.with_name('marker_first_use.py'),me.with_name('bank_marker_heads.py'),me.with_name('class_return_capacity.py')]})
    me.with_suffix('.json').write_text(json.dumps(out))
