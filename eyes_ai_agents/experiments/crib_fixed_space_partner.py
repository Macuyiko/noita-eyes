"""Consequences of one fixed space transposition and free per-character in-bank permutations."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from ortools.sat.python import cp_model
from allomorph_transcribing import QUOTE

HERE=Path(__file__).resolve().parent


@njit
def rep(parent,u):
    while parent[u]!=u:
        parent[u]=parent[parent[u]];u=parent[u]
    return u


@njit
def position_ids(pt,ct,n,partner,incoming):
    # h0 is space. The partner may be an unobserved (reserve) read position.
    m=max(pt)+1
    total=(len(pt)+1)*n
    size=total+m+1
    par=np.arange(size);edges=np.full((size,2*m),-1,np.int64)
    work=[(0,0)]
    for t,b in enumerate(pt):
        work.append((t*n+ct[t],total+b))
        for c in range(n):
            u=t*n+c;v=u+n
            edges[u,b]=v
            if b==0:
                if edges[v,0]>=0:work.append((edges[v,0],u))
                else:edges[v,0]=u
            else:edges[v,m+b]=u
            # Consecutive space arcs may share their source. Keep both.
            if b==0 and t>0 and pt[t-1]==0:work.append((v,u-n))
    for t,other in enumerate(incoming):
        if other<0:continue
        work.append((t*n+other,total+partner))
        work.append(((t+1)*n+other,total))
        for c in range(n):
            if c!=ct[t] and c!=other:work.append((t*n+c,(t+1)*n+c))
    for h in range(m+1):
        edges[total+h,0]=total+(partner if h==0 else 0 if h==partner else h)
    while work:
        a,b=work.pop();a=rep(par,a);b=rep(par,b)
        if a==b:continue
        par[b]=a
        for e in range(2*m):
            u,v=edges[a,e],edges[b,e]
            if u<0:edges[a,e]=v
            elif v>=0:work.append((u,v))
    for i in range(size):par[i]=rep(par,i)
    return par


def test(txt,ct,partner_char,n=83,kvals=(41,42)):
    abc=[' ']+sorted(set(txt)-{' '});pt=np.array([abc.index(a) for a in txt])
    partner=len(abc) if partner_char is None else abc.index(partner_char)
    ids=position_ids(pt,np.array(ct),n,partner,np.full(len(pt),-1))
    ntime=(len(pt)+1)*n;heads=ids[ntime:]
    phys=ids[:ntime].reshape(-1,n)
    # The extra sentinel denotes a new head only in the reserve case.
    count=len(abc)+int(partner_char is None)
    if len(set(heads[:count]))<count or any(len(set(r))<n for r in phys):return 'fold',None
    # Slot identifiers occurring at the same time are necessarily different.
    stamps={}
    for t,row in enumerate(phys):
        for x in row:stamps[x]=stamps.get(x,0)|(1<<t)
    real=set(heads[:count])
    def possible(x,y):
        return x==y or (not(stamps.get(x,0)&stamps.get(y,0)) and not(x in real and y in real))
    # Within ordinary stretches bank membership is constant.
    parent=list(range(len(ids)))
    def get(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for t,a in enumerate(pt):
        if a:
            for x,y in zip(phys[t],phys[t+1]):parent[get(x)]=get(y)
    p=np.array([get(x) for x in ids]);bank=p[:ntime].reshape(-1,n)
    forced_heads=p[ntime:]
    if forced_heads[partner]==forced_heads[0]:return 'bank-head',None
    model=cp_model.CpModel()
    b={x:model.NewBoolVar('') for x in np.unique(p)}
    model.Add(b[forced_heads[0]]==1);model.Add(b[forced_heads[partner]]==0)
    k=model.NewIntVar(*kvals,'')
    model.Add(sum(b[x] for x in bank[0])==k)
    for t,a in enumerate(pt):
        if a:continue
        c=ct[t];old,new=phys[t],phys[t+1]
        model.Add(b[bank[t+1,c]]==0)
        model.Add(sum(b[x] for x in bank[t+1])==k)
        for j in range(n):
            if j==c:continue
            u=b[bank[t,j]];v=b[bank[t+1,j]]
            model.Add(u<=v)
            # Exactly one other label crosses. It must travel partner -> h0.
            if not (possible(old[j],heads[partner]) and possible(new[j],heads[0])):model.Add(u==v)
            if not possible(old[j],new[j]):model.Add(v-u==1)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.max_time_in_seconds=5
    status=solver.Solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return solver.StatusName(status),None
    sets=[{j for j,x in enumerate(r) if solver.Value(b[x])} for r in bank]
    moves=[]
    for t,(a,c) in enumerate(zip(pt,ct)):
        if a:assert sets[t]==sets[t+1]
        else:
            assert sets[t]-sets[t+1]=={c} and len(sets[t+1]-sets[t])==1
            q=next(iter(sets[t+1]-sets[t]));moves.append(q)
            assert possible(phys[t,q],heads[partner]) and possible(phys[t+1,q],heads[0])
    return 'fit',dict(initial=sorted(sets[0]),incoming=moves)


def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'crib_ejected_normalizations.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    row=full['E3'];base=QUOTE.replace('\n',' ')
    cache={};out=[]
    for entry in json.loads(prior.read_bytes())['records']:
        v=entry['profile'];txt=base
        if v in ('both','one_space'):txt=txt.replace('  ',' ')
        if v in ('both','to_reveal'):txt=txt.replace('us the reveal','us to reveal')
        ct=row if entry['kind']=='target' else row[len(row)//2:]+row[:len(row)//2]
        for r in entry['results']:
            if not r['repeat'] or r['bank']['status']!='fit':continue
            word=txt[r['start']:r['start']+len(ct)];key=word,tuple(ct)
            if key not in cache:
                cache[key]=[(q,*test(word,ct,q)) for q in [None,*sorted(set(word)-{' '})]]
            res=cache[key]
            print(v,entry['kind'],r['start'],[(q,status) for q,status,_ in res if status=='fit' or status=='UNKNOWN'],flush=True)
            out.append(dict(profile=v,kind=entry['kind'],start=r['start'],results=res))
    rng=random.Random(1626);controls=[]
    for partner in (None,'t'):
        for _ in range(4):
            txt=base[41:41+len(row)]
            abc=[' ']+sorted(set(txt)-{' '});n=83;k=41
            heads=dict(zip(abc,rng.sample(range(n),len(abc))))
            x=heads[' '];upper=x<41;y=next(i for i in range(n) if (i<41)!=upper and i not in heads.values())
            if partner is not None:heads[partner]=y
            moves={a:rng.sample(range(41),41)+rng.sample(range(41,83),42) for a in abc}
            perm=list(range(n));perm[x],perm[y]=y,x;moves[' ']=perm
            root=rng.sample(range(n),n);deck=root.copy();ct=[]
            for a in txt:ct.append(deck[heads[a]]);deck=[deck[x] for x in moves[a]]
            status,_=test(txt,ct,partner)
            assert status=='fit'
            controls.append(hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest())
    files=[source,prior,Path(__file__),HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()

