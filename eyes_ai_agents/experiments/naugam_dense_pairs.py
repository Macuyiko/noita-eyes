"""Private-entry two-card obstructions across all high-repeat short motifs."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from naugam_anchor_pairs import HERE, native, relation


def collect(rows):
    motifs={}
    for name,row in rows.items():
        for start,a in enumerate(row):
            cut=row[start:start+24]
            counts=Counter(cut)
            for b,n in counts.items():
                if a==b or n<2 or counts[a]<2 or n+counts[a]<5:continue
                last=max(i for i,c in enumerate(cut) if c in (a,b))
                w=''.join('A' if c==a else 'B' if c==b else '.' for c in cut[:last+1])
                motifs.setdefault(w,(name,start,start+len(w),a,b))
    # Every qualifying shorter span has a collected extension at its own start.
    return motifs


def explicit(word,d,s,k):
    n=83
    x,y=np.indices((n,n))
    live=x!=y
    for ch in reversed(word):
        prev=np.zeros_like(live)
        for h in range(k):
            j=(h+d)%n
            u=np.where(x==h,j,np.where(x==j,h,x))
            v=np.where(y==h,j,np.where(y==j,h,y))
            prev|=((x==h)==(ch=='A'))&((y==h)==(ch=='B'))&live[(u+s)%n,(v+s)%n]
        live=prev&(x!=y)
    return live.any()


def plant(d,s,k):
    rng=random.Random(1490)
    root=rng.sample(range(83),83)
    row=[]
    deck=root.copy()
    for _ in range(160):
        h=rng.randrange(k)
        row.append(deck[h])
        j=(h+d)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    samples=collect({'plant':row})
    assert samples
    for word,(name,start,end,a,b) in samples.items():
        assert relation([row[start:end]],d,s,a,b,k).any()
    return len(samples),hashlib.sha256(bytes(root)).hexdigest()


def main():
    source=HERE.parent/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    motifs=collect(rows)
    ordered=sorted(motifs,key=lambda w:(-sum(ch!='.' for ch in w),len(w),w))
    words={w:[0 if ch=='A' else 1 if ch=='B' else 2 for ch in w] for w in ordered}
    failures={}
    controls=[plant(*args) for args in [(9,32,41),(10,32,41),(0,39,39)]]
    for d in range(42):
        for delta in range(37,47):
            s=(delta-d)%83
            if d==0 and s>41:continue
            k=min(delta,83-delta)
            for w in ordered:
                if not relation([words[w]],d,s,0,1,k).any():
                    failures[f'{d},{s}']=dict(k=k,word=w,site=motifs[w])
                    break
    print(len(motifs),len(failures),flush=True)
    for pair,r in failures.items():
        d,s=map(int,pair.split(','))
        assert not explicit(r['word'],d,s,r['k'])
        w=r['word']
        domain=words[w]
        lo,hi=r['k']+1,83
        while lo<hi:
            mid=(lo+hi)//2
            if relation([domain],d,s,0,1,mid).any():hi=mid
            else:lo=mid+1
        assert explicit(w,d,s,lo) and not explicit(w,d,s,lo-1)
        r['firstPairFeasibleWidth']=lo
    prior=HERE/'naugam_pair_local.json'
    old={(d,s) for d,s,k in json.loads(prior.read_bytes())['max_width_excluded']}
    new={tuple(map(int,p.split(','))) for p in failures}-old
    basis=HERE/'naugam_anchor_pairs.json'
    surviving={(r['d'],r['s']) for r in json.loads(basis.read_bytes())['results'] if r['witness'] is not None}
    fresh=sorted(new&surviving)
    print('outside prior W3 pair',len(new),'among 268 survivors',fresh)
    paths=[source,Path(__file__),native,HERE/'naugam_anchor_pairs.c',prior,basis]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(motifs=len(motifs),failures=failures,prior268New=fresh,outsideW3=sorted(new),controls=controls,coords='raw zero-based [start,end); all nine exposed panels',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))


if __name__=='__main__':main()
