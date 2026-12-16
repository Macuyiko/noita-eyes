"""Blind source-fragment retrieval by charging all returns to paired letter offsets."""
from pathlib import Path
import hashlib
import json
import random
import re
import numpy as np
from numba import njit

ROOT=Path(__file__).resolve().parents[1]
SIZE=128


def intervals(ct):
    seen={}
    out=[]
    for j,c in enumerate(ct):
        if c in seen:out.append((seen[c],j))
        seen[c]=j
    return np.array(out,dtype=np.int64).reshape(-1,2)


@njit
def filter_rates(text,edges):
    # For endpoints a,b use one normalized displacement h[b]-h[a].
    # Negate it when traversing the unordered letter pair in reverse.
    pairs=np.full((26,26),-1)
    group=np.zeros(len(edges),np.int64)
    sign=np.zeros(len(edges),np.int64)
    singleton=np.zeros(len(edges),np.uint8)
    ng=0
    for i,(l,r) in enumerate(edges):
        a,b=text[l],text[r]
        x,y=min(a,b),max(a,b)
        if pairs[x,y]==-1:
            pairs[x,y]=ng
            singleton[ng]=a==b
            ng+=1
        group[i]=pairs[x,y]
        sign[i]=1 if a<=b else -1
    flags=np.zeros((82,2),np.uint8)
    for rate in range(1,83):
        cost=np.zeros((ng,83),np.int64)
        for i,(l,r) in enumerate(edges):
            g=r-l
            for z in range(83):
                b=(1+g*rate-sign[i]*z)%83
                if b>=g or ((z==0)!=bool(singleton[group[i]])):cost[group[i],z]=10000
                else:cost[group[i],z]+=b
        lower=0
        ok=True
        for j in range(ng):
            best=np.min(cost[j])
            if best>=10000:ok=False;break
            lower+=best
        if ok:
            flags[rate-1,0]=1
            if lower<=len(text)-2:flags[rate-1,1]=1
    return flags


def physical(text,d,s,rng):
    root=rng.sample(range(83),83)
    heads=rng.sample(range(37),26)
    deck=root.copy()
    ct=[]
    for a in text:
        h=heads[a];ct.append(deck[h])
        j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    return ct,dict(root=root,heads=heads,d=d,s=s)


def runbank(bank,ct):
    e=intervals(ct)
    counts=[]
    passed=[]
    for i,text in enumerate(bank):
        flags=filter_rates(text[:len(ct)],e)
        counts.append([int(x) for x in flags.sum(axis=0)])
        passed.extend((i,int(x)+1) for x in np.flatnonzero(flags[:,1]))
    return dict(counts=counts,passed=passed)


def main():
    source=ROOT/'experiments/kalevala_source/resources/text.bin'
    corpus=ROOT/'data/corpus.json'
    prose=re.sub('[^a-z]','',source.read_bytes().decode('utf-8-sig').lower())
    rng=random.Random(1494)
    offsets=rng.sample(range(10000,len(prose)-10000,128),SIZE)
    bank=np.array([[ord(c)-97 for c in prose[j:j+96]] for j in offsets])
    controls=[]
    for i,d,s in [(19,33,8),(67,26,13),(103,30,11)]:
        ct,k=physical(bank[i],d,s,rng)
        rate=s*pow(d,-1,83)%83
        bysize={}
        for width in (48,72,96):
            ans=runbank(bank,ct[:width])
            assert (i,rate) in ans['passed']
            summary=[sum(v[j]>0 for v in ans['counts']) for j in (0,1)]
            print(i,rate,width,summary,len(ans['passed']),flush=True)
            bysize[width]=ans
        controls.append(dict(index=i,rate=rate,keyHash=hashlib.sha256(json.dumps(k,sort_keys=True).encode()).hexdigest(),tests=bysize))
    gate=all(c['tests'][96]['passed']==[(c['index'],c['rate'])] for c in controls)
    target={}
    if gate:
        rows=json.loads(corpus.read_bytes())['full']
        assert sum(map(len,rows.values()))==1036
        for n,row in rows.items():
            w=row[1:97];assert len(w)==96
            target[n]=dict(original=runbank(bank,w),rotated=runbank(bank,w[48:]+w[:48]))
    out=dict(controls=controls,offsets=offsets,recoveryGate=gate,target=target,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
