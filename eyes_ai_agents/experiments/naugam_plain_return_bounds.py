"""Upper bounds on repeated plaintext at consecutive sightings of a ciphertext card."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent


@njit
def transitions(n,k,d,s,longest):
    table=np.zeros((longest+1,k,k),np.uint8)
    for start in range(k):
        live=np.zeros(n,np.uint8)
        live[(start+d+s)%n]=1
        for g in range(1,longest+1):
            table[g,start]=live[:k]
            nxt=np.zeros(n,np.uint8)
            for pos in range(n):
                if live[pos]:
                    nxt[(pos+s)%n]=1
                    h=(pos-d)%n
                    if h<k:nxt[(h+s)%n]=1
            live=nxt
    return table


@njit
def score(table,segments):
    total=0
    k=table.shape[1]
    for gaps in segments:
        costs=np.zeros(k,np.int32)
        for g in gaps:
            if not g:break
            later=np.full(k,-9999,np.int32)
            for old in range(k):
                if costs[old]<0:continue
                for new in range(k):
                    if table[g,old,new]:
                        later[new]=max(later[new],costs[old]+int(old==new))
            costs=later
        best=np.max(costs)
        if best<0:return -1
        total+=best
    return total


def tracks(rows):
    segments=[]
    for row in rows:
        for c in sorted(set(row)):
            ts=[i for i,x in enumerate(row) if x==c]
            if len(ts)>=2:segments.append(np.diff(ts))
    return np.array([list(v)+[0]*(max(map(len,segments))-len(v)) for v in segments])


def tiny():
    for d,s in itertools.product(range(5),repeat=2):
        t=transitions(5,3,d,s,5)
        for start in range(3):
            for gap in range(1,6):
                hits=set()
                for middle in itertools.product(range(3),repeat=gap-1):
                    pos=(start+d+s)%5
                    for h in middle:
                        if h==pos:break
                        pos=((h if (h+d)%5==pos else pos)+s)%5
                    else:
                        if pos<3:hits.add(pos)
                assert hits==set(np.flatnonzero(t[gap,start]))
    rng=random.Random(1492)
    controls=[]
    for d,s in [(8,31),(33,8),(30,11)]:
        deck=rng.sample(range(83),83)
        origin=deck.copy()
        pt=rng.choices(range(37),k=140)
        ct=[]
        for h in pt:
            ct.append(deck[h])
            j=(h+d)%83
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        seen={}
        actual=0
        for i,c in enumerate(ct):
            actual+=c in seen and pt[i]==pt[seen[c]]
            seen[c]=i
        seg=tracks([ct])
        bound=score(transitions(83,37,d,s,seg.max()),seg)
        assert actual<=bound
        controls.append(dict(d=d,s=s,actual=actual,bound=bound,deckHash=hashlib.sha256(bytes(origin)).hexdigest()))
    return controls


def main():
    controls=tiny()
    corpus=HERE.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    seg=tracks(rows.values())
    counts=Counter(map(int,seg[seg>0]))
    tr=HERE/'naugam_offset_transfer.json'
    joint=HERE/'naugam_joined_w3.json'
    local=set.intersection(*[{(r['d'],r['s']) for r in w['results'] if r['status']=='replayed'} for w in json.loads(tr.read_bytes())['windows']])
    raw=json.loads(joint.read_bytes())['results']
    local-={(r['d'],r['s']) for r in raw if r['status'] in ('excluded','propagation exclusion')}
    common={(r['d'],r['s']) for r in raw if r['status']=='replayed'}
    out=[]
    for d,s in sorted(local):
        t=transitions(83,37,d,s,max(counts))
        hits=[g for g in counts if np.diag(t[g]).any()]
        ceiling=sum(counts[g] for g in hits)
        v=score(t,seg)
        assert v<=ceiling
        out.append(dict(d=d,s=s,gaps=sorted(hits),upper=v,independent=ceiling,common=(d,s) in common))
    for label,group in [('private',out),('common',[r for r in out if r['common']])]:
        print(label,len(group),max(r['upper'] for r in group),max(r['independent'] for r in group),
              'lags with no equal endpoints',[g for g in sorted(counts) if all(g not in r['gaps'] for r in group)],
              'best',max(group,key=lambda r:r['upper']),flush=True)
    rivals=[(g,h) for g,h in itertools.combinations(range(2,11),2) if g in counts and h in counts and all(not {g,h}<=set(r['gaps']) for r in out)]
    print('incompatible lags',rivals)
    rates={g:sorted({((b-1)*pow(g,-1,83))%83 for b in range(g)}) for g in range(2,11)}
    assert set(rates[3]) & set(rates[4]) == {0}
    assert [r for r in range(83) if any((3*r+1-j)%83==0 for j in range(3)) and any((4*r+1-j)%83==0 for j in range(4))]==[0]
    sites={g:[(name,i,i+g,row[i]) for name,row in rows.items() for i in range(len(row)-g)
              if row[i]==row[i+g] and row[i] not in row[i+1:i+g]] for g in range(2,11)}
    files=(Path(__file__),tr,joint,corpus)
    result=dict(bounds=out,counts=counts,shortReturnSites=sites,unrestrictedRatioNecessary=rates,privateIncompatibleShortLagPairs=rivals,controls=controls,coords='all panels raw0; consecutive sightings within each panel',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))

if __name__=='__main__':main()
