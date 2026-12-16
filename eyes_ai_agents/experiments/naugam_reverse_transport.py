"""Common end reset, maximum no-double window, mirrored parameter pairs."""
import hashlib
import json
import multiprocessing
from pathlib import Path
import random

from naugam_anchor_transport import calculate

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'data/corpus.json'
ROWS = json.loads(SOURCE.read_bytes())['full']
HIST = [ROWS['E4'][101:][::-1], ROWS['W4'][104:][::-1]]
TAIL = [ROWS['E4'][1:101][::-1], ROWS['W4'][1:104][::-1]]
BUDGET = sum(map(len,HIST))
def rotated():
    for step in range(1,min(map(len,HIST))):
        candidate = [h[step:]+h[:step] for h in HIST]
        if all(all(x!=y for x,y in zip(h+t,(h+t)[1:])) for h,t in zip(candidate,TAIL)):
            return step,candidate
    raise AssertionError
SHIFT, CONTROL = rotated()

def checks(history,tails,d,s):
    return [calculate(history,tails,[],41,d,s,n)['bound'] for n in (0,33)]

def evaluate(d):
    s=(41-d)%83
    return dict(d=d,s=s,target=checks(HIST,TAIL,d,s),control=checks(CONTROL,TAIL,d,s))

def plant():
    rng=random.Random(1882)
    root=rng.sample(range(83),83)
    common=rng.choices(range(41),k=33)
    hist=[];tails=[]
    for h,t in zip(HIST,TAIL):
        deck=root[:]
        seq=[]
        for i in rng.choices(range(41),k=len(h))+common+rng.choices(range(41),k=len(t)-33):
            seq.append(deck[i])
            j=(i+33)%83
            deck[i],deck[j]=deck[j],deck[i]
            deck=deck[-8:]+deck[:-8]
        hist.append(seq[:len(h)])
        tails.append(seq[len(h):])
    bounds=checks(hist,tails,33,8)
    assert all(x is not None and x<=BUDGET for x in bounds)
    return dict(bounds=bounds,key=hashlib.sha256(bytes(root+[33,8,41])).hexdigest())

if __name__=='__main__':
    gate=plant()
    with multiprocessing.Pool(8) as pool:
        results=pool.map(evaluate,range(1,83),chunksize=1)
    print(json.dumps(dict(results=results,budget=BUDGET,shift=SHIFT,plant=gate,
        frame='common reset at displayed ends; descending E4 and W4 through raw1. H3 raw E4[68,101) W4[71,104); 41 heads, guard41; reflection covers guard42',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,Path(__file__),HERE/'naugam_anchor_transport.py')})))
