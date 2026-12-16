"""Return probabilities conditional on abstract PT pattern; shared-key corpus calibration."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from numba import njit

@njit
def table(k,d,s,width):
    # Pattern identifier records all pairwise equalities of the input tuple.
    total=np.zeros(64,np.int64);hits=total.copy()
    for code in range(k**width):
        z=code;word=np.empty(width,np.int64)
        for t in range(width):
            word[t]=z%k;z//=k
        mask=0;bit=1
        for i in range(width):
            for j in range(i):
                if word[i]==word[j]:mask+=bit
                bit*=2
        pos=word[0]
        for h in word[:-1]:
            j=(h+d)%83
            if pos==h:pos=j
            elif pos==j:pos=h
            pos=(pos+s)%83
        total[mask]+=1
        hits[mask]+=pos==word[-1]
    return hits,total

@njit
def counts(words,ds,sp):
    hist=np.zeros(3,np.int64)
    for row in words:
        deck=np.arange(83)
        out=np.empty(len(row),np.int64)
        for t,h in enumerate(row):
            slot=(h-sp*t)%83
            out[t]=deck[slot]
            j=(slot+ds)%83
            deck[slot],deck[j]=deck[j],deck[slot]
            for lag in (2,3,4):
                if t>=lag and out[t-lag]==out[t]:hist[lag-2]+=1
    return hist

def measure(r):
    return [int(sum(np.count_nonzero(w[:-k]==w[k:]) for w in r)) for k in (2,3,4)]

def ties(rows):
    # Preserve the exact input positions of maximal equal CT runs >=4 as a template hypothesis.
    parent=np.tile(np.arange(len(rows)),(max(map(len,rows)),1))
    for i,w in enumerate(rows):
        for j in range(i):
            v=rows[j];n=min(len(w),len(v));pos=0
            while pos<n:
                if w[pos]!=v[pos]:pos+=1;continue
                end=pos+1
                while end<n and w[end]==v[end]:end+=1
                if end-pos>=4:
                    for t in range(pos,end):
                        a,b=parent[t,i],parent[t,j]
                        parent[t,parent[t]==a]=b
                pos=end
    return parent

def replay_test(r,d,s):
    data=[]
    for w in r:
        cards=list(range(83));out=[]
        for h in w:
            out.append(cards[h]);j=(h+d)%83;cards[j],cards[h]=cards[h],cards[j];cards=cards[-s:]+cards[:-s]
        data.append(np.array(out))
    assert measure(data)==counts(r,d,s).tolist()

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'english_grimm_source/en_space.txt',Path(__file__)]
    raw=[np.array(r[1:]) for r in json.loads(files[0].read_bytes())['full'].values()]
    target=np.array(measure(raw));parent=ties(raw)
    text=' '.join(files[1].read_text().split());letters=sorted(set(text))
    assert len(letters)<=37
    prose=np.array([letters.index(c) for c in text])
    settings=[(k,d,s) for k in (37,41) for d,s in ((33,8),(30,11))]
    models={};results={}
    for k,d,s in settings:
        model={}
        for width in (3,4):
            h,t=table(k,d,s,width)
            model[width]={int(i):[int(h[i]),int(t[i])] for i in np.flatnonzero(t)}
        models[str((k,d,s))]=model
    for mode in ('uniform','prose'):
        rng=np.random.default_rng(2019)
        stats={setting:[] for setting in settings}
        for run in range(2500):
            if mode=='prose':
                rows=[prose[start:start+len(r)].copy() for r,start in zip(raw,rng.integers(len(prose)-max(map(len,raw))+1,size=9))]
            else:rows=[rng.integers(len(letters),size=len(r)) for r in raw]
            orig=[r.copy() for r in rows]
            for i,r in enumerate(rows):
                for j in range(len(rows)):
                    m=parent[:len(r),i]==j
                    if m.any():r[m]=orig[j][np.flatnonzero(m)]
            # Couple settings at each K; each trial uses one shared letter chart across all panels.
            for k in (37,41):
                chart=rng.permutation(k)
                coded=tuple(chart[r] for r in rows)
                for d,s in ((33,8),(30,11)):
                    if run==0:replay_test(coded,d,s)
                    stats[k,d,s].append(counts(coded,d,s))
        for setting,m in stats.items():
            a=np.array(m);r=dict(mean=a.mean(axis=0).tolist(),quantiles=np.quantile(a,[.05,.5,.95],axis=0).tolist(),
                at_most_both_short=int(np.sum((a[:,0]<=target[0])&(a[:,1]<=target[1]))),
                as_steep=int(np.sum(a[:,2]-a[:,0]-a[:,1]>=target[2]-target[0]-target[1])))
            results[str((mode,*setting))]=r;print(mode,setting,np.round(r['mean'],2),r['as_steep'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(observed=target.tolist(),trials=2500,settings=results,exact_pattern_tables=models,source_alphabet=letters,coords='Nine raw1 bodies, within-panel lags 2,3,4. Raw CT literal runs >=4 at equal offsets impose input equality only in generated template; independent accidental matches allowed. Uniform on observed normalized prose alphabet or contiguous English Grimm snippets. Uniform injective shared PT slot chart per K and trial. Community parameter settings previously exposed. No seed, deck recovery or language claim.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
