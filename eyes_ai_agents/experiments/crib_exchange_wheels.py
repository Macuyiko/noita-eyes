"""Exact congruence obstructions to two cyclic banks under frozen exchanged-card schedules."""
from pathlib import Path
import hashlib
from itertools import combinations
import json
import random

import numpy as np
from crib_fixed_space_partner import QUOTE

HERE=Path(__file__).resolve().parent


def observations(txt,ct,schedule,partner):
    # Relabel after each space to make its physical transposition invisible.
    # Both reads at the bridge are recorded in the unchanged coordinate chart.
    original=list(range(83));bank=set(schedule['initial'])
    alphabet=sorted(set(txt)-{' '});prefix=[0]*len(alphabet)
    groups=[[],[]];j=0
    for t,(a,c) in enumerate(zip(txt,ct)):
        z=original[c]
        groups[int(z in bank)].append((t,z,a,tuple(prefix)))
        if a==' ':
            other=schedule['incoming'][j];j+=1
            v=original[other]
            assert z in bank and v not in bank
            groups[0].append((t,v,partner or '<reserve>',tuple(prefix)))
            original[c],original[other]=v,z
        else:prefix[alphabet.index(a)]+=1
    assert j==len(schedule['incoming'])
    return groups,alphabet


def kernel(matrix,p):
    a=matrix.copy()%p
    pivots=[];r=0
    for j in range(a.shape[1]):
        choices=np.flatnonzero(a[r:,j])
        if not len(choices):continue
        k=r+int(choices[0])
        a[[r,k]]=a[[k,r]]
        a[r]=(a[r]*pow(int(a[r,j]),-1,p))%p
        factors=a[:,j].copy();factors[r]=0
        a=(a-factors[:,None]*a[r])%p
        pivots.append(j);r+=1
    free=[j for j in range(a.shape[1]) if j not in pivots]
    basis=np.zeros((a.shape[1],len(free)),dtype=np.int64)
    for i,j in enumerate(free):basis[j,i]=1
    basis[pivots]=(-a[:r,free])%p
    assert not np.any(matrix@basis%p)
    return basis


def evaluate(obs,alphabet,n):
    cards=sorted(set(c for t,c,a,v in obs));heads=sorted(set(a for t,c,a,v in obs))
    names=[('card',c) for c in cards]+[('head',a) for a in heads]+[('turn',a) for a in alphabet]
    mat=np.zeros((len(obs),len(names)),dtype=np.int64)
    for i,(t,c,a,prefix) in enumerate(obs):
        mat[i,names.index(('card',c))]=1
        mat[i,names.index(('head',a))]=-1
        mat[i,-len(alphabet):]=prefix
    primes=[41] if n==41 else [2,3,7]
    null={p:kernel(mat,p) for p in primes}
    fail=[]
    for mask in range(1,1<<len(primes)):
        ps=[p for j,p in enumerate(primes) if mask>>j&1]
        modulus=int(np.prod(ps))
        for kind in ('card','head'):
            buckets={}
            for i,(k,name) in enumerate(names):
                if k==kind:
                    sig=tuple(tuple(null[p][i]) for p in ps)
                    buckets.setdefault(sig,[]).append(name)
            for vals in buckets.values():
                if len(vals)>n//modulus:fail.append(dict(kind=kind,modulus=modulus,values=vals))
    fail.sort(key=lambda f:(-f['modulus'],f['kind']))
    return dict(order=n,observations=len(obs),variables=len(names),null_dimensions={p:m.shape[1] for p,m in null.items()},obstruction=fail[0] if fail else None)


def run(txt,ct,s,partner):
    groups,abc=observations(txt,ct,s,partner)
    k=len(s['initial'])
    return [evaluate(g,abc,n) for g,n in zip(groups,[83-k,k])]


def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'crib_fixed_space_partner.json'
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];base=QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')
    txt=base[6:6+len(row)]
    rec=next(r for r in json.loads(prior.read_bytes())['records'] if (r['kind'],r['profile'],r['start'])==('target','to_reveal',6))
    results=[dict(partner=q,wheels=run(txt,row,s,q)) for q,status,s in rec['results'] if status=='fit']
    rng=random.Random(1627);controls=[]
    for case in range(16):
        k=41+case%2;abc=sorted(set(txt));heads=dict(zip(abc,rng.sample(range(83),len(abc))))
        h=heads[' '];q=rng.choice(list(range(k,83) if h<k else range(k)))
        partner=next((a for a,z in heads.items() if z==q),None)
        steps={a:[rng.randrange(k),rng.randrange(83-k)] for a in abc if a!=' '}
        root=rng.sample(range(83),83);deck=root.copy();ct=[];incoming=[]
        for a in txt:
            ct.append(deck[heads[a]])
            if a==' ':
                incoming.append(deck[q]);deck[h],deck[q]=deck[q],deck[h]
            else:
                x,y=steps[a]
                deck=[deck[(i-x)%k] for i in range(k)]+[deck[k+(i-y)%(83-k)] for i in range(83-k)]
        s=dict(initial=root[:k] if h<k else root[k:],incoming=incoming)
        assert not any(v['obstruction'] for v in run(txt,ct,s,partner))
        controls.append(hashlib.sha256(json.dumps([root,heads,steps,q]).encode()).hexdigest())
    print([(r['partner'],[(w['order'],bool(w['obstruction'])) for w in r['wheels']]) for r in results])
    files=[source,prior,Path(__file__),HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,controls=controls,raw='E3[0:137), edited literal source offset6',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
