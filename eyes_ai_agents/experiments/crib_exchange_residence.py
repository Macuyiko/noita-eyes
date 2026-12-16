"""Schedule-independent fixed-bank propagation and cyclic congruences from forced residences."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from crib_exchange_wheels import kernel,QUOTE

HERE=Path(__file__).resolve().parent


def propagate(txt,ct,k,n):
    segments=[[]];eject=[];segids=[]
    for a,c in zip(txt,ct):
        segids.append(len(segments)-1);segments[-1].append((a,c))
        if a==' ':eject.append(c);segments.append([])
    states=[[-1]*n for _ in segments]
    heads={a:-1 for a in set(txt)};heads[' ']=1
    def mark(arr,i,v):
        if arr[i]!=-1 and v!=arr[i]:raise ValueError('incompatible bank requirements')
        arr[i]=v
    for t,c in enumerate(eject):mark(states[t+1],c,0)
    while True:
        before=sum(r.count(-1) for r in states)+list(heads.values()).count(-1)
        for t,(r,chunk) in enumerate(zip(states,segments)):
            for a,c in chunk:
                if heads[a]!=-1:mark(r,c,heads[a])
                if r[c]!=-1:mark(heads,a,r[c])
            for bit,size in ((1,k),(0,n-k)):
                count=r.count(bit)
                if count>size:raise ValueError('capacity exceeded')
                if count==size:
                    for c in range(n):
                        if r[c]==-1:mark(r,c,1-bit)
        for t,dead in enumerate(eject):
            a,b=states[t:t+2]
            for c in range(n):
                if c==dead:continue
                if a[c]==1:mark(b,c,1)
                if b[c]==0:mark(a,c,0)
            choices=[c for c in range(n) if c!=dead and a[c]!=1 and b[c]!=0]
            known=[c for c in choices if a[c]==0 and b[c]==1]
            if not choices or len(known)>1:raise ValueError('invalid crossing count')
            if known or len(choices)==1:
                inc=(known or choices)[0]
                mark(a,inc,0);mark(b,inc,1)
                for c in choices:
                    if c!=inc:
                        if a[c]!=-1:mark(b,c,a[c])
                        if b[c]!=-1:mark(a,c,b[c])
        after=sum(r.count(-1) for r in states)+list(heads.values()).count(-1)
        if before==after:return states,heads,segids,eject


def residence_chart(txt,ct,states,segids,bank):
    # Every certified residence keeps one unrotated coordinate for its
    # duration. Distinct cards' overlapping residences must occupy distinct slots.
    abc=sorted(set(txt)-{' '});cnt=np.zeros(len(abc),dtype=int)
    residence={};lifes={}
    for c in range(83):
        for t,s in enumerate(states):
            if s[c]!=bank:continue
            u=residence.get((t-1,c),(t,c))
            residence[t,c]=u;lifes.setdefault(u,[]).append(t)
    observed=[];q='<swap>'
    for i,(s,c,a) in enumerate(zip(segids,ct,txt)):
        if states[s][c]==bank:observed.append((residence[s,c],a,cnt.copy()))
        if a==' ':
            if bank==0:observed.append((residence[s+1,c],q,cnt.copy()))
            incoming=[z for z in range(83) if z!=c and states[s][z]==0 and states[s+1][z]==1]
            if incoming:
                z=incoming[0]
                observed.append((residence[s+bank,z],(' ' if bank else q),cnt.copy()))
        else:cnt[abc.index(a)]+=1
    return observed,lifes,abc,q


def wheel(txt,ct,states,headbanks,segids,eject,bank,n):
    observed,lifes,abc,q=residence_chart(txt,ct,states,segids,bank)
    nodes=sorted({u for u,a,v in observed});heads=sorted({a for u,a,v in observed})
    variables=len(nodes)+len(heads)+len(abc)
    mat=np.zeros((len(observed),variables),dtype=int)
    for t,(u,a,v) in enumerate(observed):
        mat[t,nodes.index(u)]=1;mat[t,len(nodes)+heads.index(a)]=-1;mat[t,-len(abc):]=v
    primes=[41] if n==41 else [2,3,7]
    null={p:kernel(mat,p) for p in primes}
    wrong=[]
    for subset in range(1,1<<len(primes)):
        ps=[p for j,p in enumerate(primes) if subset>>j&1];mod=int(np.prod(ps))
        sig=[tuple(tuple(null[p][i]) for p in ps) for i in range(len(nodes)+len(heads))]
        for t in range(len(states)):
            groups={}
            for i,u in enumerate(nodes):
                if t in lifes[u]:groups.setdefault(sig[i],[]).append(u)
            for vals in groups.values():
                if len(vals)>n//mod:wrong.append(dict(segment=t,modulus=mod,cards=[c for _,c in vals]))
        groups={}
        for i,a in enumerate(heads):
            if a!=q:groups.setdefault(sig[i+len(nodes)],[]).append(a)
        for vals in groups.values():
            if len(vals)>n//mod:wrong.append(dict(modulus=mod,heads=vals))
    wrong.sort(key=lambda r:-r['modulus'])
    return dict(order=n,observations=len(observed),obstruction=wrong[0] if wrong else None)


def evaluate(txt,ct,k):
    try:states,headbanks,segids,eject=propagate(txt,ct,k,83)
    except ValueError as ex:return dict(impossible=str(ex))
    return dict(roles=headbanks,fully_fixed=[i for i,s in enumerate(states) if -1 not in s],
                wheels=[wheel(txt,ct,states,headbanks,segids,eject,b,n) for b,n in ((0,83-k),(1,k))])


def main():
    source=HERE.parent/'data/corpus.json';d=json.loads(source.read_bytes())['full'];assert sum(map(len,d.values()))==1036
    row=d['E3'];txt=QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')[6:6+len(row)]
    results={k:evaluate(txt,row,k) for k in (41,42)}
    print(results,flush=True)
    rng=random.Random(1627);controls=[]
    for j in range(16):
        k=41+j%2;heads=dict(zip(sorted(set(txt)),rng.sample(range(83),len(set(txt)))))
        h=heads[' '];q=rng.choice(list(range(k,83) if h<k else range(k)))
        steps={a:(rng.randrange(k),rng.randrange(83-k)) for a in heads}
        root=rng.sample(range(83),83);deck=root.copy();ct=[]
        for a in txt:
            ct.append(deck[heads[a]])
            if a==' ':deck[h],deck[q]=deck[q],deck[h]
            else:
                x,y=steps[a];deck=[deck[(i-x)%k] for i in range(k)]+[deck[k+(i-y)%(83-k)] for i in range(83-k)]
        kspace=k if h<k else 83-k
        r=evaluate(txt,ct,kspace)
        assert not r.get('impossible') and not any(w['obstruction'] for w in r['wheels'])
        assert all(g<0 or (g==1)==((heads[a]<k)==(h<k)) for a,g in r['roles'].items())
        controls.append(hashlib.sha256(json.dumps([root,heads,q,steps]).encode()).hexdigest())
    files=[source,Path(__file__),HERE/'crib_exchange_wheels.py',HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,controls=controls,raw='E3[0:137), edited literal source offset6',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()

