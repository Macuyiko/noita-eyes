"""Can a selected letter chart suppress the N2019 return wave on fresh English?"""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from naugam_return_prediction import ties
from naugam_return_wave import histogram, theoretical

def main():
    here = Path(__file__).parent
    files = [here.parent/'data/corpus.json', here/'english_grimm_source/en_space.txt',
             here/'naugam_return_prediction.py', here/'naugam_return_wave.py', Path(__file__)]
    rows = [np.array(w[1:]) for w in json.loads(files[0].read_bytes())['full'].values()]
    text = ' '.join(files[1].read_text().split())
    letters = sorted(set(text))
    lookup = {ch:i for i,ch in enumerate(letters)}
    prose = np.array([lookup[ch] for ch in text])
    split = len(prose)//2
    parent = ties(rows)
    def draw(section, rng):
        originals = [section[a:a+len(w)] for w,a in zip(rows,rng.integers(len(section)-max(map(len,rows))+1,size=9))]
        return tuple(np.where(parent[:len(w),i]==i,w,
                     np.array([originals[j][t] for t,j in enumerate(parent[:len(w),i])])) for i,w in enumerate(originals))
    mass = np.array([sum(len(w)-lag for w in rows) for lag in range(5,41)])
    obs = np.array([sum(np.sum(w[:-lag]==w[lag:]) for w in rows) for lag in range(5,41)])
    results = []
    for d,s in ((33,8),(30,11)):
        rng = np.random.default_rng(202012)
        train = [draw(prose[:split],rng) for _ in range(8)]
        curve = theoretical(41,d,s)[4:]
        x = curve-np.average(curve,weights=mass)
        filt = x/(mass@np.square(x))
        def amplitude(chart,case):
            return float(histogram(tuple(chart[w] for w in case),d,s)[4:]@filt)
        chart = rng.permutation(41)
        score = np.mean([amplitude(chart,w) for w in train])
        for _ in range(2000):
            a,b = rng.choice(41,2,replace=False)
            chart[a],chart[b] = chart[b],chart[a]
            proposed = np.mean([amplitude(chart,w) for w in train])
            if proposed < score:
                score = proposed
            else:
                chart[a],chart[b] = chart[b],chart[a]
        target = float(obs@filt)
        held = [draw(prose[split:],rng) for _ in range(1000)]
        stats = {}
        rank = np.argsort(-np.bincount(prose[:split]),kind='stable')
        slots = np.arange(41)
        charts = {'selected':chart,'alphabetical':slots}
        for name,order in [('edges',np.argsort(-abs(slots-20),kind='stable')),
                           ('middle',np.argsort(abs(slots-20),kind='stable')),
                           ('spread',(slots*16)%41)]:
            c = np.empty(len(letters),dtype=int)
            c[rank] = order[:len(letters)]
            charts[name] = c
        for name,c in charts.items():
            amps = np.array([amplitude(c,w) for w in held])
            stats[name] = dict(median=float(np.median(amps)),at_or_below=int(sum(amps<=target)),q=np.quantile(amps,[.05,.95]).tolist())
        # Confirm card trajectory calculation with the physical deck on the first held-out trial.
        counts = np.zeros(40,int)
        for word in held[0]:
            deck=list(range(83)); encoded=[]
            for h in chart[word]:
                encoded.append(deck[h]); j=(h+d)%83
                deck[h],deck[j]=deck[j],deck[h]
                deck=deck[-s:]+deck[:-s]
            for lag in range(1,41):
                counts[lag-1]+=sum(a==b for a,b in zip(encoded,encoded[lag:]))
        assert np.array_equal(counts,histogram(tuple(chart[w] for w in held[0]),d,s))
        results.append(dict(d=d,s=s,target=target,chart=chart[:len(letters)].tolist(),train=float(score),holdout=stats))
    out=dict(letters=letters,results=results,split=split,seed=202012,trials=1000,proposals=2000,
             coords='Nine previously exposed raw[1:end) bodies; N2019 same-offset ties. First half of normalized English source for training, second half for held-out excerpts. Objective minimizes amplitude, independent of target value. 8 training corpora.',
             hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
    print(results)
if __name__=='__main__':
    main()
