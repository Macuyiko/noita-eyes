"""Retrospective fixed-tick predictions across panel sides and laps."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
def score(rows,train_east,within=False):
    first=[r for k,r in rows.items() if k.startswith('E')==train_east]
    second=[r for k,r in rows.items() if k.startswith('E')!=train_east]
    if within:
        return [sum(r[t]==r[(t+delta)%83] for r in rows.values() for t in range(83,len(r))) for delta in range(83)]
    seen=[{r[t] for r in first} for t in range(83)]
    # Count distinct eye labels at a given held-side tick just once.
    ticks=[{r[t] for r in second if t<len(r)} for t in range(83,max(map(len,second)))]
    return [sum(len(x & seen[(t+d)%83]) for t,x in enumerate(ticks)) for d in range(83)]
def summarize(a):
    return dict(correct=a[0],larger=sum(x>a[0] for x in a[1:]),tied=sum(x==a[0] for x in a[1:]),scores=a)
def plant(rows,rng,k):
    deck=rng.sample(range(83),83)
    heads=rng.sample(range(83),k)
    out={n:[] for n in rows}
    for t in range(max(map(len,rows.values()))):
        groups=sorted({r[t] for r in rows.values() if t<len(r)})
        chosen=dict(zip(groups,rng.sample(heads,len(groups))))
        for n,r in rows.items():
            if t<len(r):out[n].append(deck[(chosen[r[t]]+t)%83])
    return out,hashlib.sha256(bytes(deck+heads)).hexdigest()

def main():
    source=HERE.parent/'data/corpus.json';r=json.loads(source.read_bytes())['full']
    rows={n:row[1:] for n,row in r.items()}
    def tests(x):
        return [score(x,True),score(x,False),score(x,True,True)]
    actual=list(map(summarize,tests(rows)))
    rng=random.Random(1888);plants={}
    for k in (26,37,60,83):
        runs=[]
        for _ in range(128):
            generated,key=plant(rows,rng,k)
            # At every raw offset, panel equality groups are preserved exactly.
            result=tests(generated)
            runs.append(dict(key=key,correct=[a[0] for a in result],other_at_least=[sum(x>=a[0] for x in a[1:]) for a in result]))
        plants[k]=runs
    return dict(actual=actual,plants=plants,seed=1888,
        frame='common raw1 reset, first lap raw[1,84), second raw[84,end). Primary east first -> west second, secondary reverse side and within-panel. Full data previously exposed. No table fitting.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))
