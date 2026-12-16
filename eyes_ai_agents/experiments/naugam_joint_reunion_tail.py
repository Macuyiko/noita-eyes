"""Extend the N833 construction by changing unfrozen prefix tapes and initial decks."""
import hashlib
import json
import random
from pathlib import Path

import numpy as np
from numba import njit
from naugam_joint_reunion_circle import root,score as prefix_score


@njit
def loss(circle,e,w):
    prefix = prefix_score(circle,e,w)
    inverse = np.empty(83,np.int64)
    for j in range(83):
        inverse[circle[j]]=j
    loss_tail = 0.
    for row in (e,w):
        deck = circle.copy()
        pos = inverse.copy()
        for t in range(25,len(row)):
            c = row[t]
            i = pos[c]
            j = (i+1)%83
            h = (i*33+(t-25)*8)%83
            if t>=50 and h>=41:
                loss_tail += 1+0.035*min(h-40,83-h)
            other = deck[j]
            deck[i],deck[j] = other,c
            pos[c],pos[other] = j,i
    return prefix,loss_tail


@njit
def refine(initial,e,w,seed,steps):
    np.random.seed(seed)
    order=initial.copy()
    prefix,tail=loss(order,e,w)
    best=tail
    saved=order.copy()
    for step in range(steps):
        # A translation of a short contiguous packet exchanges it with an equal packet.
        width = 1 if np.random.random()<0.90 else np.random.randint(2,6)
        i,j = np.random.randint(83),np.random.randint(83)
        if min((i-j)%83,(j-i)%83)<width:
            continue
        trial=order.copy()
        for k in range(width):
            a,b=(i+k)%83,(j+k)%83
            trial[a],trial[b]=order[b],order[a]
        p,t=loss(trial,e,w)
        delta=3*(p-prefix)+(t-tail)
        temp=0.07+0.85*(1-step/steps)**2
        if delta<=0 or np.random.random()<np.exp(-delta/temp):
            order,prefix,tail=trial,p,t
            if p==0 and t<best:
                saved,best=order.copy(),t
                if best==0:
                    break
    return saved,best


def forward(deck,heads):
    out=[]
    deck=deck.copy()
    for h in heads:
        out.append(deck[h])
        j=(h+33)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-8:]+deck[:-8]
    return out,deck


def rootdeck(order,e):
    deck=[0]*83
    for j,c in enumerate(order):
        deck[j*33%83]=int(c)
    for c in e[1:25][::-1]:
        deck=deck[8:]+deck[:8]
        j=deck.index(c)
        i=(j-33)%83
        deck[i],deck[j]=deck[j],deck[i]
    return deck


def replay(key,rows):
    out={}
    for n,row in rows.items():
        deck=key.copy()
        tape=[]
        for c in row[1:]:
            h=deck.index(c)
            tape.append(h)
            _,deck=forward(deck,[h])
        assert forward(key,tape)[0]==row[1:]
        out[n]=dict(heads=tape,bad=[t for t,h in enumerate(tape,1) if h>=41])
    return out


if __name__=='__main__':
    base=Path(__file__).with_name('naugam_joint_reunion_circle.json')
    source=root/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    rows={n:full[n] for n in ('E1','W1')}
    record=json.loads(base.read_bytes())['solution']
    key=record['deck']
    _,raw25=forward(key,record['heads']['E1'][:24])
    target_start=np.array([raw25[i*33%83] for i in range(83)])
    prefix_labels=set(rows['E1'][1:50]+rows['W1'][1:50])
    rng=random.Random(1963001)
    unused=sorted(set(range(83))-prefix_labels)
    remap=dict(zip(unused,rng.sample(unused,len(unused))))
    private=[remap.get(c,c) for c in key]
    plant={}
    for n in rows:
        tape=record['heads'][n]+[rng.randrange(41) for _ in rows[n][50:]]
        plant[n]=[rows[n][0]]+forward(private,tape)[0]
        assert plant[n][1:50]==rows[n][1:50]
    results={}
    for name,pair in [('plant',plant),('target',rows)]:
        saved=target_start.copy()
        e,w=(np.array(pair[n]) for n in ('E1','W1'))
        assert prefix_score(saved,e,w)==0
        scores=[]
        for trial in range(16):
            start=saved if trial%4 else target_start
            candidate,val=refine(start,e,w,1963001+trial,40000)
            if not scores or val<min(scores):
                saved=candidate
            scores.append(val)
            if val==0:
                break
        fitted=rootdeck(saved,e)
        check=replay(fitted,pair)
        assert all(all(t>=50 for t in v['bad']) for v in check.values())
        results[name]=dict(scores=scores,key=fitted,key_hash=hashlib.sha256(bytes(fitted)).hexdigest(),replay=check)
        print(name,min(scores),{n:x['bad'] for n,x in check.items()},flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        planted_key_hash=hashlib.sha256(bytes(private)).hexdigest(),known_prefix_labels=len(prefix_labels),
        original_replay=replay(key,rows),coords='E1/W1 raw[1,end), all exposed and optimized, original [1,50) witness frozen separately. 16x40000 proposals per case.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,base,Path(__file__),Path(__file__).with_name('naugam_joint_reunion_circle.py'))}),indent=1))
