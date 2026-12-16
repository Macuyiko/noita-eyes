"""Independent transition check and suffix-only comparison for the two published waves."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
from naugam_return_wave import theoretical,histogram
from naugam_return_prediction import ties

def direct(k,d,s):
    p=np.zeros(83)
    for h in range(k):p[(h+d+s)%83]+=1/k
    out=[]
    for lag in range(1,41):
        q=np.zeros(83);hits=0
        for x,mass in enumerate(p):
            for h in range(k):
                hits+=(mass/k if x==h else 0)
                j=(h+d)%83;q[((j if x==h else h if x==j else x)+s)%83]+=mass/k
        out.append(hits);p=q
    return np.array(out)

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_return_prediction.json',here/'naugam_return_wave.json',here/'shifted_triple_calibration.json',here/'english_grimm_source/en_space.txt',here/'naugam_return_wave.py',here/'naugam_return_prediction.py',Path(__file__)]
    rows=[np.array(w[1:]) for w in json.loads(files[0].read_bytes())['full'].values()]
    locks=json.loads(files[3].read_bytes())['locked_body_lengths']
    tails=[w[l:] for w,l in zip(rows,locks)]
    tables=json.loads(files[1].read_bytes())['exact_pattern_tables']
    text=' '.join(files[4].read_text().split());letters=sorted(set(text));prose=np.array([letters.index(c) for c in text])
    result={}
    for k in (37,41):
        for d,s in ((33,8),(30,11)):
            p=direct(k,d,s);assert np.allclose(p,theoretical(k,d,s))
            for lag in (2,3):
                cases=tables[str((k,d,s))][str(lag+1)].values()
                assert np.isclose(sum(v[0] for v in cases)/k**(lag+1),p[lag-1])
            mass=np.array([sum(max(0,len(row)-lag) for row in tails) for lag in range(5,41)])
            obs=np.array([sum(np.count_nonzero(row[:-lag]==row[lag:]) for row in tails) for lag in range(5,41)])
            x=p[4:]-np.average(p[4:],weights=mass);f=x/np.sum(mass*x*x);value=float(obs@f)
            rng=np.random.default_rng(20201);samples=[]
            for _ in range(2500):
                chart=rng.permutation(k)
                coded=tuple(chart[prose[start:start+len(w)]] for w,start in zip(tails,rng.integers(len(prose)-max(map(len,tails))+1,size=9)))
                samples.append(float(histogram(coded,d,s)[4:]@f))
            print(k,d,s,round(value,3),sum(v<=value for v in samples),flush=True)
            result[str((k,d,s))]=dict(observed=value,at_or_below=sum(v<=value for v in samples),median=float(np.median(samples)))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,body_locks=locks,suffix_cells=sum(map(len,tails)),trials=2500,coords='Remove N2018 locked openings then compute only within-suffix lag5..40 pairs. Independent English excerpts per tail, one random chart per trial. All target exposed. Full 40-step curve independently recomputed by direct transition enumeration and lag2,3 checked against exact input-tuple counts.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
