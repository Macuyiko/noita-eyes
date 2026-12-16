"""Fold fixed-shuffle position identities before testing a fixed space crossing between banks."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from ortools.sat.python import cp_model
from allomorph_transcribing import QUOTE,encode,passes
from allomorph_guarded import guarded

HERE=Path(__file__).resolve().parent


@njit
def find(par,x):
    while x!=par[x]:
        par[x]=par[par[x]]
        x=par[x]
    return x


@njit
def fold(pt,ct,classes,n):
    tmax=len(pt);size=(tmax+1)*n
    par=np.arange(size);types=int(max(classes))+1
    trans=np.full((size,2*types),-1,np.int64)
    prev=np.full(max(pt)+1,-1,np.int64)
    queue=[(0,0)]
    for t,b in enumerate(classes):
        for c in range(n):
            x=t*n+c
            trans[x,b]=x+n
            trans[x+n,types+b]=x
        h=pt[t];q=t*n+ct[t]
        if prev[h]>=0:queue.append((prev[h],q))
        prev[h]=q
    while queue:
        x,y=queue.pop();x=find(par,x);y=find(par,y)
        if x==y:continue
        par[y]=x
        for b in range(2*types):
            u,v=trans[x,b],trans[y,b]
            if u<0:trans[x,b]=v
            elif v>=0:queue.append((u,v))
    for i in range(size):par[i]=find(par,i)
    return par.reshape(tmax+1,n)


def banks(txt,ct,classes,emit,bank_sizes):
    n=sum(bank_sizes)
    pt,_=encode(txt,'free')
    physical=fold(pt,np.array(ct),np.array(classes),n)
    assert all(len(set(row))==n for row in physical)
    assert len({physical[i,c] for i,c in enumerate(ct)})==len(set(txt))
    # Identify bank variables when positions are equal; link consecutive
    # times for every card on ordinary moves, which preserve the two banks.
    total=(len(txt)+1)*n
    parent=list(range(total))
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    def merge(a,b):
        x=root(a);y=root(b)
        if x!=y:parent[y]=x
    for i,row in enumerate(physical):
        for c,x in enumerate(row):
            a=i*n+c;merge(a,int(x))
            if i<len(txt) and txt[i]!=' ':merge(a,a+n)
    labels=np.array([root(i) for i in range(total)]).reshape(len(txt)+1,n)
    model=cp_model.CpModel()
    var={int(x):model.NewBoolVar('') for x in np.unique(labels)}
    times=[0]+[t+1 for t,c in enumerate(txt) if c==' ']
    for t in times:model.Add(sum(var[x] for x in labels[t])==bank_sizes[0])
    # Exactly one card goes each way for any fixed space row with one
    # cross-bank pair. Zero crossing was already ruled out by static capacity.
    for t in times[1:]:
        loss=[]
        for j in range(n):
            before=var[labels[t-1,j]];after=var[labels[t,j]]
            if before.Index()==after.Index():continue
            u=model.NewBoolVar('')
            model.Add(u<=before);model.Add(u+after<=1);model.Add(u>=before-after)
            loss.append(u)
        model.Add(sum(loss)==1)
        c=ct[t-1]
        if emit=='cross':model.Add(var[labels[t-1,c]]!=var[labels[t,c]])
        elif emit=='stay':model.Add(var[labels[t-1,c]]==var[labels[t,c]])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=20
    status=solver.Solve(model)
    result=dict(status=solver.StatusName(status),groups=len(var))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        states=[{i for i in range(n) if solver.Value(var[labels[t,i]])} for t in times]
        assert all(len(s)==bank_sizes[0] for s in states)
        assert all(len(a-b)==len(b-a)==1 for a,b in zip(states,states[1:]))
        result.update(initial=sorted(states[0]),changes=[[sorted(a-b),sorted(b-a)] for a,b in zip(states,states[1:])])
    return result


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    row=data['E3'];txt=QUOTE.replace('\n',' ')[41:41+len(row)]
    pt,_=encode(txt,'free');alphabet=sorted(set(txt)-{' '});out=[]
    for shift in (0,1,7,17,34,51,68,85,119):
        stream=row[shift:]+row[:shift];ct=np.array(stream)
        records=[]
        for single in [None,*alphabet]:
            classes=np.array([1 if c==' ' else 2 if c==single else 0 for c in txt])
            ok=bool(passes(pt,ct,classes,83))
            record=dict(single=single,passes=ok)
            if ok:
                record['guarded']=bool(guarded(pt,ct,classes,83))
                # Both positions read at a space are fixed across all space
                # occurrences, so whether its emitted card crosses is constant.
                record['banks']={e:banks(txt,stream,classes,e,(41,42)) for e in ('stay','cross')}
            records.append(record)
        print(shift,[(r['single'],r['guarded'],[x['status'] for x in r['banks'].values()]) for r in records if r['passes']],flush=True)
        out.append(dict(shift=shift,cases=records))
    rng=random.Random(1625);controls=[]
    for mode in ('stay','cross'):
        for seed in range(4):
            rows=[rng.sample(range(41),41)+rng.sample(range(41,83),42) for _ in range(3)]
            heads=dict(zip(sorted(set(txt)),rng.sample(range(83),len(set(txt)))))
            x=heads[' '];pool=range(41) if x<41 else range(41,83)
            y=x if mode=='cross' else rng.choice([h for h in pool if h!=x])
            z=rng.choice(list(range(41,83) if x<41 else range(41)))
            rows[1][y],rows[1][z]=rows[1][z],rows[1][y]
            root=rng.sample(range(83),83);deck=root.copy();trace=[]
            classes=[1 if c==' ' else 2 if c=='t' else 0 for c in txt]
            for c,b in zip(txt,classes):
                trace.append(deck[heads[c]])
                nxt=deck.copy()
                for h,v in enumerate(rows[b]):nxt[v]=deck[h]
                deck=nxt
            assert passes(pt,np.array(trace),np.array(classes),83)
            assert 'initial' in banks(txt,trace,classes,mode,(41,42))
            controls.append(hashlib.sha256(json.dumps([rows,heads,root]).encode()).hexdigest())
    files=[source,Path(__file__),HERE/'allomorph_transcribing.py',HERE/'allomorph_guarded.py',HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,controls=controls,raw='E3[0:137) source literal offset41',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
