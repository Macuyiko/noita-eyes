"""Read-window reachability and a frozen multivariate repeat-distance check."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from naugam_return_prediction import ties
from naugam_return_wave import histogram

def step_table(read,d,s):
    table=[]
    for pos in range(83):
        moves = [(((h+d)%83 if pos==h else h if pos==(h+d)%83 else pos)+s)%83 for h in read]
        table.append(({m for h,m in zip(read,moves) if h==pos},
                      {m for h,m in zip(read,moves) if h!=pos}))
    return table

def lost(row,table):
    for card in sorted(set(row)):
        possible=set(range(83))
        for t,ct in enumerate(row):
            possible=set().union(*(table[p][int(ct!=card)] for p in possible))
            if not possible:
                return dict(card=int(card),t=t)
    return None

def physical(word,d,s,rng):
    deck=list(rng.permutation(83))
    result=[]
    for h in word:
        result.append(deck[h])
        j=(h+d)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    return result

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'english_grimm_source/en_space.txt',
           here/'naugam_selected_chart_wave.json',here/'naugam_return_wave.py',
           here/'naugam_return_prediction.py',Path(__file__)]
    corpus=json.loads(files[0].read_bytes())['full']
    rows=[np.array(w[1:]) for w in corpus.values()]
    prior=json.loads(files[2].read_bytes())
    letters=prior['letters']
    text=' '.join(files[1].read_text().split())
    lookup={c:i for i,c in enumerate(letters)}
    prose=np.array([lookup[c] for c in text])
    split=prior['split']
    rank=np.argsort(-np.bincount(prose[:split]),kind='stable')
    parent=ties(rows)
    def draw(rng):
        originals=[prose[a:a+len(w)] for w,a in zip(rows,rng.integers(split,len(prose)-max(map(len,rows))+1,size=9))]
        return [np.array([originals[j][t] for t,j in enumerate(parent[:len(w),i])]) for i,w in enumerate(rows)]
    rng=np.random.default_rng(202100)
    cases=[draw(rng) for _ in range(2000)]
    obs=np.array([sum(np.sum(w[:-lag]==w[lag:]) for w in rows) for lag in range(2,41)])
    result=[]
    for old in prior['results']:
        d,s=old['d'],old['s']
        slots=np.arange(41)
        charts={'alphabetical':np.arange(len(letters)),'selected':np.array(old['chart'])}
        for name,order in [('edges',np.argsort(-abs(slots-20),kind='stable')),
                           ('middle',np.argsort(abs(slots-20),kind='stable')),('spread',(slots*16)%41)]:
            c=np.empty(len(letters),dtype=int)
            c[rank]=order[:len(letters)]
            charts[name]=c
        for name,c in charts.items():
            table=step_table(c,d,s)
            plant=physical(rng.choice(c,140),d,s,rng)
            assert lost(plant,table) is None
            assert np.array_equal(histogram((np.array([c[0]]*140),),d,s),
                [sum(a==b for a,b in zip(w,w[l:])) for w in [physical([c[0]]*140,d,s,rng)] for l in range(1,41)])
            failures={}
            for panel,row in zip(corpus,rows):
                bad=lost(row,table)
                if bad:
                    t=bad['t']
                    lo=t
                    while lo>0 and lost(row[lo:t+1],table) is None:
                        lo-=1
                    local=lost(row[lo:t+1],table)
                    failures[panel]=dict(raw=[lo+1,t+2],card=local['card'])
            data=np.array([histogram(tuple(c[w] for w in case),d,s)[1:] for case in cases])
            mean=data[:1000].mean(axis=0)
            var=data[:1000].var(axis=0)+1
            dist=lambda a:(((a-mean)**2)/var).sum(axis=-1)
            score=float(dist(obs))
            extreme=int(sum(dist(data[1000:])>=score))
            res=dict(d=d,s=s,chart=name,heads=c.tolist(),failures=failures,score=score,at_least_as_far=extreme)
            result.append(res)
            print(d,s,name,len(failures),extreme,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,counts=obs.tolist(),
        definition='Previously exposed nine raw[1:end) bodies; private decks. Certified absent single-card paths over actual heads, raw header-inclusive half-open failure intervals. Lag2..40 squared standardized error: 1000 reference and 1000 calibration corpora, new draws in second half of Grimm incorporating N2019 ties. Seed 202100. Correlated lags jointly calibrated.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
if __name__=='__main__':
    main()
