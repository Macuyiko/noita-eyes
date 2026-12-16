"""Parameter-predicted return wave; amplitude measured away from the community-selected short lags."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from numba import njit
from naugam_return_prediction import ties

def theoretical(k,d,s):
    p=np.zeros(83);p[(np.arange(k)+d+s)%83]=1/k
    out=[]
    for lag in range(1,41):
        out.append(p[:k].sum()/k)
        # Ordinary rotation is the default, with two disjoint effects per chosen head.
        q=np.roll(p,s)
        for h in range(k):
            j=(h+d)%83;v=(p[h]-p[j])/k
            q[(h+s)%83]-=v;q[(j+s)%83]+=v
        assert abs(q.sum()-1)<1e-10 and q.min()>-1e-12
        p=q
    return np.array(out)

@njit
def histogram(rows,d,s):
    result=np.zeros(40,np.int64)
    for row in rows:
        a=np.arange(83);ct=np.empty(len(row),np.int64)
        for t,h in enumerate(row):
            slot=(h-s*t)%83;j=(slot+d)%83;ct[t]=a[slot]
            a[slot],a[j]=a[j],a[slot]
            for lag in range(1,min(40,t)+1):
                if ct[t]==ct[t-lag]:result[lag-1]+=1
    return result

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'english_grimm_source/en_space.txt',here/'naugam_return_prediction.py',Path(__file__)]
    raw=[np.array(w[1:]) for w in json.loads(files[0].read_bytes())['full'].values()]
    target=np.array([sum(np.count_nonzero(r[:-l]==r[l:]) for r in raw) for l in range(1,41)])
    mass=np.array([sum(len(r)-l for r in raw) for l in range(1,41)])
    parent=ties(raw);copy=[(i,j,np.flatnonzero(parent[:len(w),i]==j)) for i,w in enumerate(raw) for j in range(9) if i!=j and np.any(parent[:len(w),i]==j)]
    text=' '.join(files[1].read_text().split());letters=sorted(set(text));prose=np.array([letters.index(c) for c in text])
    results={};trials=5000
    for k in (37,41):
        settings=[(33,8),(30,11)]
        # Weighted regression on the theoretical curve, with a fitted constant lag rate.
        filters={};curves={}
        for d,s in settings:
            p=theoretical(k,d,s)[4:];x=p-np.average(p,weights=mass[4:])
            filters[d,s]=x/np.sum(mass[4:]*x*x);curves[d,s]=p
        for mode in ('uniform_heads','english'):
            rng=np.random.default_rng(2020)
            amps={key:[] for key in settings}
            for run in range(trials):
                if mode=='english':
                    data=[prose[start:start+len(r)] for r,start in zip(raw,rng.integers(len(prose)-max(map(len,raw))+1,size=9))]
                    chart=rng.permutation(k)
                else:
                    data=[rng.integers(k,size=len(r)) for r in raw];chart=np.arange(k)
                panel=[r.copy() for r in data]
                for i,j,ix in copy:panel[i][ix]=data[j][ix]
                heads=tuple(chart[p] for p in panel)
                for d,s in settings:amps[d,s].append(float(histogram(heads,d,s)[4:]@filters[d,s]))
            for d,s in settings:
                obs=float(target[4:]@filters[d,s]);a=np.array(amps[d,s]);below=int(np.count_nonzero(a<=obs))
                v=dict(observed=obs,synthetic_mean=float(a.mean()),quantiles=np.quantile(a,[.01,.05,.5,.95,.99]).tolist(),at_or_below=below,exact_iid_curve=curves[d,s].tolist())
                print(k,d,s,mode,round(obs,3),v['quantiles'][:3],below,flush=True)
                results[str((k,d,s,mode))]=v
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,trials=trials,lag_counts=target.tolist(),coords='Each raw[1,end), lags5..40 inclusive within panel, slope fitted with exposure-weighted intercept. Theory and filter fixed by D,S,K alone, no tuning of period, phase or lag selection to current results. Retrospective; historical corpus/parameters seen. Controls retain long equal-offset runs as PT ties and use shared letter chart across all panels.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
