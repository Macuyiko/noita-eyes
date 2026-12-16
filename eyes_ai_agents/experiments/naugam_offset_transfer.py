"""Check frozen swap/rotation settings on two other families, with private entries."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import random

from naugam_e3_offsets import trace
import naugam_private_returns as engine
from naugam_full_domains import ROOT


def check(job):
    d,s,text,reverse,plant=job
    engine.D,engine.S=d,s
    r=engine.encode(text[::-1] if reverse else text,15000 if reverse else 2500,planted=plant)
    if 'word' in r:
        if reverse:r['word']=[36-h for h in reversed(r['word'])]
        origins,_=trace(r['word'],d,s)
        assert len(set(zip(origins,text)))==len(set(origins))==len(set(text))
    return dict(d=d,s=s,**r)


def run():
    src=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('naugam_e3_offsets.json')
    d=json.loads(src.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    archive=json.loads(prior.read_bytes())
    e3={(c['d'],c['s']):c for c in archive['cases']+archive['reversed_retry']}
    candidates=sorted(pair for pair,c in e3.items() if c['status']=='replayed')
    assert len(candidates)==320
    rng=random.Random(1427)
    control=[]
    for delta,step in [(33,8),(30,11)]:
        p=rng.choices(range(37),k=45)
        origins,_=trace(p,delta,step)
        deck=rng.sample(range(83),83);ct=[deck[o] for o in origins]
        for rev in (False,True):
            key=[36-h for h in reversed(p)] if rev else p
            r=check((delta,step,ct,rev,key))
            assert r['status'] in ('replayed','capped')
            control.append(r['status'])
    results=[]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for name,start in [('W1',7),('E4',65)]:
            text=d[name][start:start+45]
            first=list(pool.map(check,[(a,b,text,False,None) for a,b in candidates],chunksize=2))
            second=list(pool.map(check,[(c['d'],c['s'],text,True,None) for c in first if c['status']=='capped']))
            final={(c['d'],c['s']):c for c in first+second}
            print(name,Counter(c['status'] for c in final.values()),flush=True)
            results.append(dict(panel=name,raw_start=start,results=list(final.values())))
    return dict(windows=results,plants=control,coords='raw0 half-open; separate 45-cell windows, retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (src,prior,Path(__file__),Path(engine.__file__),ROOT/'experiments/naugam_full_domains.py')})


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(run()))
