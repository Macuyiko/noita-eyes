"""Compare the established short-lag repeat profile using the same fixed directed-pair ensemble."""
from shifted_triple_calibration import euler,measure,summary
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,random
def lags(rows):
    return [sum(a==b for r in rows for a,b in zip(r,r[k:])) for k in (2,3,4)]
if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'shifted_triple_calibration.json',here/'shifted_triple_calibration.py',Path(__file__)]
    rows=[r[1:] for r in json.loads(files[0].read_bytes())['full'].values()]
    locks=json.loads(files[1].read_bytes())['locked_body_lengths']
    rng=random.Random(20181);observed=lags(rows)
    counts=[Counter() for _ in range(5)];joint=Counter()
    for _ in range(6000):
        out=[r[:k-1]+euler(r[k-1:],rng) for r,k in zip(rows,locks)]
        a,b,c=lags(out);tr=measure(out)
        for hist,v in zip(counts,(a,b,c,a+b,tr)):hist[v]+=1
        joint[a+b<=sum(observed[:2]),tr==0]+=1
    results=[]
    for hist,x in zip(counts,observed+[sum(observed[:2]),0]):
        results.append(dict(observed=x,mean=sum(k*v for k,v in hist.items())/6000,lower_or_equal=sum(v for k,v in hist.items() if k<=x),upper_or_equal=sum(v for k,v in hist.items() if k>=x),range=[min(hist),max(hist)]))
    print(results,flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(statistics=results,order=['lag2','lag3','lag4','lag2+lag3','shifted_triple_pairs'],joint={str(k):v for k,v in joint.items()},trials=6000,coords="Raw1 all nine, within-panel, fixed opening locks and per-panel directed bigram counts as N2018. Joint lag2+3 chosen before this draw, after longstanding exposure to observed lags; descriptive only.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
