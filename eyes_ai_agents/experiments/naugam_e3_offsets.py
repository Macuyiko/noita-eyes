"""Census of guarded K37 Naugam offsets on the fixed 45-cell E3 window."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import random
import naugam_private_returns as returns
from naugam_full_domains import ROOT
from pathlib import Path


def trace(word,d,s):
    deck=list(range(83));orig=[]
    for h in word:
        orig.append(deck[h]);j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    return orig,deck


def evaluate(job):
    d,s,row,plant,*reverse=job
    text=row[:45]
    returns.D,returns.S=d,s
    out=returns.encode(list(reversed(text)) if reverse else text,15000 if reverse else 2500,planted=plant)
    word=out.get('word')
    if word is not None:
        if reverse:
            word=[36-h for h in reversed(word)]
            out['word']=word
        orig,deck=trace(word,d,s)
        mirror,_=trace([36-h for h in word],(-d)%83,(-s)%83)
        assert len(set(zip(orig,mirror)))==len(set(orig))==len(set(mirror))
        by_slot=dict(zip(orig,text));inverse=dict(zip(text,orig))
        assert len(inverse)==len(by_slot)
        for c in text:assert by_slot[inverse[c]]==c
        # Keep the word fixed. Complete unused origin labels freely. Count
        # all extensions through the next two cells in the readable window.
        ways=[]
        for h in range(37):
            slot=deck[h]
            if slot in by_slot and by_slot[slot]!=row[45] or row[45] in inverse and inverse[row[45]]!=slot:
                continue
            state=deck.copy();j=(h+d)%83;state[h],state[j]=state[j],state[h]
            state=state[-s:]+state[:-s]
            for g,v in enumerate(state[:37]):
                mapping=by_slot|{slot:row[45]}
                if v in mapping and mapping[v]!=row[46] or row[46] in mapping.values() and mapping.get(v)!=row[46]:
                    continue
                ways.append((h,g))
        out['extension_count']=len(ways)
        out['first_extension']=ways[:1]
    return dict(d=d,s=s,**out)


def run():
    path=ROOT/'data/corpus.json'
    raw=json.loads(path.read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    row=raw['E3'][12:59]
    representatives=[(d,s) for d in range(83) for s in range(83)
                     if 37<=(s+d)%83<=46 and (d,s)<=((-d)%83,(-s)%83)]
    assert len(representatives)==415
    rng=random.Random(1426);plants=[]
    for d,s in [(40,2),(0,41),(37,0),(30,11)]:
        w=rng.choices(range(37),k=47)
        slots,_=trace(w,d,s)
        deck=rng.sample(range(83),83);ct=[deck[o] for o in slots]
        z=evaluate((d,s,ct,w[:45]))
        assert z['status'] in ('replayed','capped')
        plants.append(z['status'])
    with ProcessPoolExecutor(max_workers=8) as pool:
        cases=list(pool.map(evaluate,[(d,s,row,None) for d,s in representatives],chunksize=2))
        retry=list(pool.map(evaluate,[(c['d'],c['s'],row,None,True) for c in cases if c['status']=='capped']))
    return dict(cases=cases,reversed_retry=retry,plants=plants,coords='E3 raw[12:57) fit; E3 raw[57:59) retrospective check; all other panels excluded from fitting',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (path,Path(__file__),Path(returns.__file__),ROOT/'experiments/naugam_full_domains.py')})


if __name__=='__main__':
    r=run()
    print(Counter(c['status'] for c in r['cases']),sum(bool(c.get('extension_count')) for c in r['cases']))
    Path(__file__).with_suffix('.json').write_text(json.dumps(r))
