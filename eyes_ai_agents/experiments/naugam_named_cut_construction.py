"""Fit an actual master permutation to nine named cuts, then freeze it for extension."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from numba import njit
from naugam_named_card_cuts import plant,root


@njit
def loss(order,rows,headers,z):
    n=83
    inv=np.empty(n,np.int64)
    for i,c in enumerate(order): inv[c]=i
    value=0.
    for panel in range(len(rows)):
        delta=z-33*inv[headers[panel]]
        pos=inv.copy()
        deck=order.copy()
        for t,c in enumerate(rows[panel]):
            i=pos[c]
            head=(i*33+8*t+delta)%n
            if head>=41:
                value+=1+0.045*min(head-40,83-head)
            j=(i+1)%83
            b=deck[j]
            deck[i],deck[j]=b,c
            pos[c],pos[b]=j,i
    return value


@njit
def optimize(order,rows,headers,z,seed,steps):
    np.random.seed(seed)
    order=order.copy()
    value=loss(order,rows,headers,z)
    best=value
    keep=order.copy()
    for t in range(steps):
        i,j=np.random.randint(83),np.random.randint(83)
        if i==j:continue
        order[i],order[j]=order[j],order[i]
        v=loss(order,rows,headers,z)
        temp=0.055+0.95*(1-t/steps)**2
        if v<=value or np.random.random()<np.exp((value-v)/temp):
            value=v
            if best>v:
                best,keep=v,order.copy()
                if best==0:break
        else:
            order[i],order[j]=order[j],order[i]
    return keep,best


def verify(order,rows,headers,z):
    key=[0]*83
    for i,c in enumerate(order): key[i*33%83]=int(c)
    report=[]
    for row,h in zip(rows,headers):
        cut=(z-key.index(h))%83
        deck=key[-cut:]+key[:-cut] if cut else key.copy()
        assert deck[z]==h
        tape=[]
        for c in row[:29]:
            i=deck.index(c)
            tape.append(i)
            j=(i+33)%83
            deck[i],deck[j]=deck[j],deck[i]
            deck=deck[-8:]+deck[:-8]
        report.append(tape)
    return dict(key=key,key_hash=sha256(bytes(key)).hexdigest(),tapes=report,
                train_bad=sum(h>=41 for tape in report for h in tape[:24]),
                test_bad=sum(h>=41 for tape in report for h in tape[24:29]))


def trial(rows,headers,z):
    fit=np.array([r[:24] for r in rows])
    rng=np.random.default_rng(1976001+z)
    best=None
    bestval=float('inf')
    for attempt in range(24):
        init=rng.permutation(83) if attempt%4==0 else best
        order,v=optimize(init,fit,np.array(headers),z,1976001+attempt,40000)
        if v<bestval:
            best,bestval=order,v
        if v==0:break
    check=verify(best,rows,headers,z)
    assert (check['train_bad']==0)==(bestval==0)
    return dict(attempts=attempt+1,score=bestval,**check)


if __name__=='__main__':
    src=root/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    records={}
    for z in (0,82):
        synth,key=plant(rows,headers,rows[0][0],z,1976000+z)
        for label,seq,hs in [('plant',synth,headers),('actual',rows,headers),('permuted',rows,headers[1:]+headers[:1])]:
            rec=trial(seq,hs,z)
            records[f'{z}/{label}']=rec
            if label=='plant':rec['hidden_key_hash']=sha256(bytes(key)).hexdigest()
            print(z,label,rec['train_bad'],rec['test_bad'],rec['attempts'],flush=True)
    paths=(src,Path(__file__),Path(__file__).with_name('naugam_named_card_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,
        coordinates='All raw[1,25) training, raw[25,30) exposed retrospective transfer; test cells scored on unrestricted inverse, no refitting. 24x40000 proposals max/case.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
