"""Marker-triggered ordinary rotations, arbitrary post-marker resets and common entry."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import linear_sum_assignment
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
N=83


class Clock:
    def __init__(self,k,s):
        self.k,self.s=k,s
        self.base=np.arange(N)
        self.win=np.array([((self.base-i*s)%N)<k for i in range(N)])
    def chart(self,rows,prev=None,key=False):
        dom=np.ones((N,N),dtype=bool)
        if prev is not None:dom[prev,:self.k]=False
        for row in rows:
            for i,c in enumerate(row):
                dom[c]&=self.win[i%N]
                if not dom[c].any():return None
        labels=np.flatnonzero(~dom.all(axis=1))
        idx,slots=linear_sum_assignment(~dom[labels])
        if not dom[labels[idx],slots].all():return None
        if not key:return True
        deck=np.full(N,-1)
        deck[slots]=labels[idx]
        deck[deck<0]=sorted(set(range(N))-set(labels))
        return deck.tolist()

    def intervals(self,rows):
        cuts=set()
        for row in rows:
            a=0
            for b in range(1,len(row)+1):
                while self.chart([row[a:b]]) is None:
                    cuts.add(frozenset(row[a:b-1]))
                    a+=1
        return sorted([sorted(c) for c in cuts],key=lambda c:(len(c),c))

    def validate(self,rows,mask,replay=False):
        active=set(mask)
        prefixes=[]
        segments=[]
        for pi,row in enumerate(rows):
            start=0;prev=None
            for i in [t for t,c in enumerate(row[:-1]) if c in active]+[len(row)-1]:
                cut=row[start:i+1]
                if prev is None:prefixes.append(cut)
                else:
                    if self.chart([cut],prev) is None:
                        while self.chart([cut[:-1]],prev) is None:cut=cut[:-1]
                        return [-prev-1]+[c+1 for c in sorted(set(cut[:-1]))]
                    segments.append((pi,start,cut,prev))
                start=i+1;prev=row[i]
        if self.chart(prefixes) is None:
            reduced=[r[:] for r in prefixes]
            for p in range(len(rows)):
                old=reduced[p]
                lo,hi=0,len(old)
                while lo<hi:
                    m=(lo+hi)//2;reduced[p]=old[:m]
                    if self.chart(reduced) is None:hi=m
                    else:lo=m+1
                reduced[p]=old[:lo]
            assert self.chart(reduced) is None
            return sorted({c+1 for r in reduced for c in r[:-1]})
        if replay:
            root=self.chart(prefixes,key=True)
            for row in prefixes:
                assert all((root.index(c)-i*self.s)%N<self.k for i,c in enumerate(row))
            for p,t,row,prev in segments:
                deck=self.chart([row],prev,key=True)
                assert deck.index(prev)>=self.k
                assert all((deck.index(c)-i*self.s)%N<self.k for i,c in enumerate(row))
        return None


def optimize(clock,rows,limit=4000):
    cuts=[[c+1 for c in v] for v in clock.intervals(rows)]
    calls=0
    for k in range(1,16):
        clauses=CardEnc.atmost(list(range(1,84)),bound=k,encoding=EncType.seqcounter).clauses
        with Solver(name='cadical195',bootstrap_with=clauses+cuts) as sat:
            while sat.solve():
                mask=sorted(b-1 for b in sat.get_model() if 1<=b<=83)
                nogood=clock.validate(rows,mask)
                if nogood is None:
                    assert len(mask)==k and clock.validate(rows,mask,True) is None
                    return dict(minimum=k,mask=mask,calls=calls)
                assert not any((v-1 in mask if v>0 else -v-1 not in mask) for v in nogood)
                sat.add_clause(nogood);cuts.append(nogood);calls+=1
                if calls>=limit:return dict(lower=k,calls=calls)
    return dict(lower=16,calls=calls)


def job(args):
    k,s,rows=args
    c=Clock(k,s)
    train=optimize(c,[v for i,v in enumerate(rows) if i not in (7,8)])
    extension='unfitted'
    if 'mask' in train:extension=c.validate(rows,train['mask'],True) is None
    full=optimize(c,rows)
    rare=c.validate(rows,[0,27])
    return dict(k=k,s=s,train=train,extends=extension,full=full,rare_pass=rare is None)


def main():
    src=ROOT/'data/corpus.json';corpus=json.loads(src.read_bytes())
    rows=[corpus['full'][p] for p in corpus['names']]
    assert sum(map(len,rows))==1036 and corpus['names'][7:]==['W4','E5']
    rng=random.Random(1434);c=Clock(27,31);markers={0,27,65}
    root=rng.sample(range(N),N);plant=[]
    for row in rows:
        deck=root.copy();out=[]
        for _ in row:
            v=deck[rng.randrange(27)];out.append(v)
            if v in markers:
                rng.shuffle(deck)
                j=deck.index(v);deck[82],deck[j]=deck[j],deck[82]
            else:deck=deck[31:]+deck[:31]
        plant.append(out)
    assert c.validate(plant,markers,True) is None
    control=optimize(c,plant)
    assert control.get('minimum',99)<=3
    with ProcessPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(job,[(k,s,rows) for k in (27,37) for s in range(k,42)]))
    print([(x['k'],x['s'],x['full'],x['extends']) for x in results],flush=True)
    out=dict(control=control,control_key_hash=hashlib.sha256(bytes(root+sorted(markers))).hexdigest(),results=results,
       coords='full raw0, common entry, post-marker private decks; W4/E5 retrospective reserve; all panels already exposed',
       hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__': main()
