"""Conditional alias-choice test with fixed panel margins and neighbors' forced classes."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import json
import random
from static_notch_clock import CORPUS,ties,classes

def setup(data):
    e=ties(data)
    cls=classes([(data[k][t],data[j][u]) for group in e.values() for (k,t),(j,u) in group])
    train={k for group in e.values() for pair in group for k,t in pair}
    grams=defaultdict(set)
    for k,row in data.items():
        for i in range(len(row)-3):grams[tuple(row[i:i+4])].add(k)
    cases={}
    for k in sorted(set(data)-train):
        raw=data[k]
        ok=[False]+[True]*(len(raw)-1)
        for i in range(len(raw)-3):
            if len(grams[tuple(raw[i:i+4])])>1:ok[i:i+4]=[False]*4
        cells=defaultdict(list)
        for i in range(1,len(raw)):
            if ok[i] and cls.count(cls[raw[i]])>1:cells[cls[raw[i]]].append(i)
        contexts={i:[(s,cls[raw[i+s]]) for s in (-1,1) if 0<=i+s<len(raw) and ok[i+s]] for vs in cells.values() for i in vs}
        cases[k]=(raw,cells,contexts)
    return cases

def stats(raw,ctx):
    return Counter((raw[i],side,neighbor) for i in ctx for side,neighbor in ctx[i])

def score(maps):
    seen=Counter();total=0
    for m in maps:
        total+=sum(v*seen[key] for key,v in m.items())
        seen.update(m)
    return total

def sample(case,rng):
    raw,cells,ctx=case
    for attempt in range(1,100001):
        draw=raw.copy()
        for ids in cells.values():
            values=[raw[i] for i in ids]
            rng.shuffle(values)
            for i,v in zip(ids,values):draw[i]=v
        if all(a!=b for a,b in zip(draw,draw[1:])):return stats(draw,ctx),attempt
    raise RuntimeError('conditional sampler exhausted')

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    cases=setup(data)
    obs=score([stats(raw,ctx) for raw,_,ctx in cases.values()])
    rng=random.Random(2081);n=3999;hist=Counter();attempts=Counter()
    for _ in range(n):
        tables=[]
        for k,case in cases.items():
            m,a=sample(case,rng);tables.append(m);attempts[k]+=a
        hist[score(tables)]+=1
    # Compare against an independent direct pair count on observed contexts.
    events={k:[(raw[i],s,c) for i in ctx for s,c in ctx[i]] for k,(raw,_,ctx) in cases.items()}
    keys=list(events)
    assert obs==sum(a==b for i,k in enumerate(keys) for j in keys[i+1:] for a in events[k] for b in events[j])
    # Known selective spelling: among many valid draws choose the one most
    # consistent with a shared random spelling preference for left/right contexts.
    bias_rng=random.Random(2082)
    pref={event:bias_rng.random() for event in sorted({(x,s,c) for raw,groups,ctx in cases.values() for ids in groups.values() for i in ids for s,c in ctx[i] for x in {raw[j] for j in ids}})}
    plants=[]
    for _ in range(16):
        tables=[]
        for case in cases.values():
            choices=[sample(case,bias_rng)[0] for _ in range(64)]
            tables.append(max(choices,key=lambda m:sum(v*pref[e] for e,v in m.items())))
        plants.append(score(tables))
    p=Path(__file__)
    out=dict(observed=obs,null_histogram=hist,upper_draws=sum(v for x,v in hist.items() if x>=obs),lower_draws=sum(v for x,v in hist.items() if x<=obs),draws=n,attempts=attempts,plants=plants,seeds=[2081,2082],panels={k:dict(eligible=len(ctx),neighbor_observations=len(events[k])) for k,(_,_,ctx) in cases.items()},coordinates='raw zero-based header-inclusive; raw0 masked',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('static_notch_clock.py'),p.with_name('paperclip_hidden_predecessor.py'))})
    print(obs,sorted(hist.items()),out['upper_draws'],plants,out['panels'])
    p.with_suffix('.json').write_text(json.dumps(out,indent=1))

if __name__=='__main__':main()
