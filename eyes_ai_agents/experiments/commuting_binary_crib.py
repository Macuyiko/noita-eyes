"""Free binary letter classes and arbitrary commuting class permutations via orbit lattices."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import gcd
from pathlib import Path
import random
from commuting_crib_graph import HERE,PRIMES,charts,abelian_component


def masks(eqs,dim,p):
    # For orbit size divisible by p, any two kernel relations in Z^2
    # have determinant zero mod p. Columns are (total moves,class-one moves).
    sums=[sum(w) for w in eqs]
    divisor=gcd(*sums) or 1
    sums=[v//divisor for v in sums]
    pivot=next((i for i,n in enumerate(sums) if n%p),None)
    rows=[]
    if pivot is not None:
        w=eqs[pivot]
        for v,n in zip(eqs,sums):
            rows.append([(sums[pivot]*a-n*b)%p for a,b in zip(v,w)])
    rows.append([1]+[0]*(dim-1))  # swapping class names preserves the model
    r=0
    piv=[]
    for j in range(dim):
        h=next((h for h in range(r,len(rows)) if rows[h][j]),None)
        if h is None:continue
        row=rows[h]
        rows[r],rows[h]=row,rows[r]
        inv=pow(row[j],-1,p)
        row=rows[r]=[(v*inv)%p for v in row]
        for h in range(len(rows)):
            if h!=r and rows[h][j]:
                k=rows[h][j]
                rows[h]=[(a-k*b)%p for a,b in zip(rows[h],row)]
        piv.append(j)
        r+=1
    free=sorted(set(range(dim))-set(piv))
    if len(free)>17:return None
    def generate():
        for vals in product((0,1),repeat=len(free)):
            x=[0]*dim
            for j,v in zip(free,vals):x[j]=v
            for j,row in zip(piv,rows):
                k=-sum(row[h]*v for h,v in zip(free,vals))%p
                if k>1:break
                x[j]=k
            else:yield tuple(x)
    return generate()


def verify_component(graph,mask,sizes):
    labels,heads,eqs=graph
    ones=[i for i,v in enumerate(mask) if v]
    def coords(v):return (sum(v),sum(v[i] for i in ones))
    relations=[coords(v) for v in eqs]
    # Every rank-two kernel has such a triangular integral basis.
    for n in sizes:
        if n<max(len(labels),len(heads)):continue
        for a in range(1,n+1):
            if n%a:continue
            c=n//a
            if any(y%c for x,y in relations):continue
            for b in range(a):
                if any((x-(y//c)*b)%a for x,y in relations):continue
                def signature(v):
                    x,y=coords(v)
                    return (x-(y//c)*b)%a,y%c
                if all(len({signature(v) for v in vs})==len(vs) for vs in (labels,heads)):
                    return n,a,b,c


def test(word,ct):
    comp=sorted(charts(word,ct,'all'),key=lambda g:len(g[0]),reverse=True)
    top=comp[0]
    dim=len(top[0][0])
    sizes=set(abelian_component(*top))
    if max(len(top[0]),len(top[1]))==1:raise ValueError('singleton primary component')
    pending=set(sizes)
    checked=0
    time_gcd=gcd(*(sum(v) for v in top[2]))
    for p in PRIMES:
        orbit_sizes=sorted(n for n in pending if (n//gcd(n,time_gcd))%p==0)
        if not orbit_sizes:continue
        gen=masks(list(top[2]),dim,p)
        if gen is None:continue
        for mask in gen:
            checked+=1
            shape=verify_component(top,mask,orbit_sizes)
            if shape and all(verify_component(c,mask,range(1,84)) for c in comp[1:]):
                return dict(status='pass',mask=mask,shape=shape,checked=checked)
        pending.difference_update(orbit_sizes)
    return dict(status='cap' if pending else 'NO',pending=sorted(pending),checked=checked)


def main():
    source=HERE.parent/'data/corpus.json'
    quote=HERE/'naugam_transcribing_scan.json'
    prev=HERE/'commuting_crib_graph.json'
    data=json.loads(source.read_bytes())['full']
    text=json.loads(quote.read_bytes())['quote'].replace('\n',' ')
    rng=random.Random(1856)
    plants=[]
    for group in ('cyclic','product'):
        k=81 if group=='product' else 83
        if group=='product':
            def add(a,b):return ((a//9+b//9)%9)*9+(a%9+b%9)%9
        else:
            def add(a,b):return (a+b)%83
        word=text[7:110]
        chars=sorted(set(word))
        heads=dict(zip(chars,rng.sample(range(k),len(chars))))
        classes=dict(zip(chars,rng.choices([0,1],k=len(chars))))
        steps=[1,10] if group=='product' else [8,17]
        deck=rng.sample(range(83),83)
        ct=[]
        phase=0
        for a in word:
            ct.append(deck[add(phase,heads[a])])
            phase=add(phase,steps[classes[a]])
        out=test(word,ct)
        assert out['status']=='pass'
        plants.append(dict(group=group,result=out,key_sha256=sha256(json.dumps([deck,heads,classes,steps],sort_keys=True).encode()).hexdigest()))
    cases={}
    for tag,group in json.loads(prev.read_bytes())['results'].items():
        batch=[]
        for r in group:
            ct=data[r['panel']][1:]
            if tag=='rotated':ct=ct[len(ct)//2:]+ct[:len(ct)//2]
            for i in r['abelian']:
                batch.append(dict(panel=r['panel'],offset=i,**test(text[i:i+len(ct)],ct)))
        cases[tag]=batch
    return dict(cases=cases,plants=plants,seed=1856,coords='raw[1:end), offsets in literal passage',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,quote,prev,Path(__file__),HERE/'commuting_crib_graph.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
