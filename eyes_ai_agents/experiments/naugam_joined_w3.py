"""Require a single path for the two West-3 return clusters and their neighbors."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import random

from naugam_offset_transfer import check
from naugam_e3_offsets import trace
import naugam_private_returns as engine

HERE=Path(__file__).resolve().parent

def small_core(job):
    d,s,text=job
    engine.D,engine.S=d,s
    tracked=sorted(c for c,n in Counter(text).items() if n>1)
    def test(labels):
        return engine.encode(text,4000,tracked=set(labels))['status']
    if test(tracked)!='excluded':return None
    for c in tracked.copy():
        trial=[x for x in tracked if x!=c]
        if test(trial)=='excluded':tracked=trial
    return dict(d=d,s=s,tracked=tracked,drop=[test([x for x in tracked if x!=c]) for c in tracked])


def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'naugam_anchor_pairs.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    text=rows['W3'][70:115]
    pairs=[(r['d'],r['s']) for r in json.loads(prior.read_bytes())['results'] if r['witness'] is not None]
    assert len(pairs)==268
    rng=random.Random(1491)
    controls=[]
    for d,s in [(30,11),(33,8)]:
        word=rng.choices(range(37),k=len(text))
        root=rng.sample(range(83),83)
        origin,_=trace(word,d,s)
        ct=[root[o] for o in origin]
        for rev in (False,True):
            r=check((d,s,ct,rev,[36-h for h in reversed(word)] if rev else word))
            assert r['status'] in ('replayed','capped')
            controls.append(dict(d=d,s=s,reverse=rev,status=r['status'],keyHash=hashlib.sha256(bytes(root)).hexdigest()))
    with ProcessPoolExecutor(max_workers=8) as pool:
        first=list(pool.map(check,[(d,s,text,False,None) for d,s in pairs],chunksize=2))
        print('first',Counter(r['status'] for r in first),flush=True)
        second=list(pool.map(check,[(r['d'],r['s'],text,True,None) for r in first if r['status']=='capped']))
        final={(r['d'],r['s']):r for r in first+second}
        excluded=[p for p,r in final.items() if r['status'] in ('excluded','propagation exclusion')]
        print('final',Counter(r['status'] for r in final.values()),flush=True)
        cores=list(pool.map(small_core,[(d,s,text) for d,s in sorted(excluded)[:8]]))
    paths=[source,prior,Path(__file__),Path(engine.__file__),HERE/'naugam_full_domains.py',HERE/'naugam_offset_transfer.py',HERE/'naugam_e3_offsets.py']
    out=dict(controls=controls,results=list(final.values()),cores=cores,reverseRetries=len(second),coords='W3 raw [70,115); exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print('cores',cores,flush=True)

if __name__=='__main__':main()
