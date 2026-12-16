import itertools
import json
import math
import random
from hashlib import sha256
from pathlib import Path

import numpy as np
from numba import njit

import common_reset
from symbolic_tails import HERE, K, N, ROOT, replay

POSITIONS = (25, 25)
WIDTH = (73, 81)
REPEATS = (0, 1, 2, 4, 5, 7, 8, 10, 12, 17)
CAP = 40000
SEEDS = 8


def groups():
    result = []
    for t in REPEATS:
        result.append(((0, 15+t+2*(t>=12)), (0, 45+t+2*(t>=12)),
                       (1, 20+t), (1, 55+t)))
    return result


def candidates():
    tied = groups()
    flat = [[i + (WIDTH[0] if p else 0) for p,i in g] for g in tied]
    occupied = {x for g in flat for x in g}
    moves = flat + [[x] for x in range(sum(WIDTH)) if x not in occupied]
    indices = np.full((len(moves),4),-1,np.int32)
    for i, a in enumerate(moves):
        indices[i,:len(a)] = a
    return np.asarray(flat,np.int32),indices


@njit
def score(eyes, groups, word):
    frames = np.empty((154,39),np.int16)
    hit = np.zeros((83,83),np.int16)
    totals = np.zeros(83,np.int16)
    maxima = np.zeros(83,np.int16)
    deck = np.arange(83,dtype=np.int16)
    scratch = deck.copy()
    for t in range(154):
        if t == 73:
            for j in range(83):
                deck[j]=j
        x=eyes[t]
        totals[x]+=1
        for j in range(39):
            card=deck[j]
            frames[t,j]=card
            hit[x,card]+=1
            if hit[x,card]>maxima[x]:
                maxima[x]=hit[x,card]
        for j in range(83):
            cut = 121-j if word[t] and j>=39 else j
            scratch[j]=deck[(cut+44)%83]
        deck,scratch=scratch,deck
    miss=0
    for x in range(83):
        miss+=totals[x]-maxima[x]
    conflict=0
    for i in range(len(groups)):
        best=1000
        for h in range(39):
            penalty=0
            for j in range(4):
                t=groups[i,j]
                eye=eyes[t]
                penalty+=maxima[eye]-hit[eye,frames[t,h]]
                for k in range(j):
                    other=groups[i,k]
                    if (eyes[other]==eye) != (frames[other,h]==frames[t,h]):
                        penalty+=1
            best=min(best,penalty)
        conflict+=best
    return miss,conflict


@njit
def search(eyes,tied,moves,seed):
    np.random.seed(seed)
    bits=np.random.randint(0,2,len(moves))
    word=np.zeros(154,np.int8)
    for i in range(len(moves)):
        for p in moves[i]:
            if p>=0:
                word[p]=bits[i]
    miss,pen=score(eyes,tied,word)
    initial=(miss,pen)
    current=5*miss+2*pen
    best=current
    best_word=word.copy()
    best_pair=initial
    for t in range(40000):
        if best==0:
            break
        j=np.random.randint(0,len(moves))
        for p in moves[j]:
            if p>=0:
                word[p]^=1
        m,h=score(eyes,tied,word)
        candidate=5*m+2*h
        temperature=7.0*(1-(t%10000)/10000)+0.3
        if candidate<=current or np.random.random()<math.exp((current-candidate)/temperature):
            current=candidate
            if current<best:
                best=current
                best_pair=m,h
                best_word=word.copy()
        else:
            for p in moves[j]:
                if p>=0:
                    word[p]^=1
        if (t+1)%10000==0:
            word=best_word.copy()
            current=best
    return initial,best_pair,best_word


def plant():
    rng=random.Random(608)
    deck=rng.sample(range(N),N)
    flags=[rng.randrange(2) for _ in range(K)]
    heads=[[rng.randrange(K) for _ in range(n)] for n in (78,93)]
    if heads[0][0]==heads[1][0]:
        heads[1][0]=(heads[1][0]+1)%K
    for g in groups():
        h=rng.randrange(K)
        for p,t in g:
            heads[p][t]=h
    rows=[]
    words=[]
    for line,w in zip(heads,WIDTH,strict=True):
        state=deck.copy()
        raw=[]
        word=[]
        for h in line:
            raw.append(state[h])
            word.append(flags[h])
            state=state[-39:]+state[:-39]
            if flags[h]:
                state[39:]=reversed(state[39:])
        rows.append(raw)
        words.extend(word[:w])
    assert [replay(row,deck,flags)[0] for row in rows]==heads
    return rows,np.asarray(words,np.int8),(deck,flags)


def exact(rows, word):
    fits=[r[:n] for r,n in zip(rows,WIDTH,strict=True)]
    n=WIDTH[0]
    bits=[sum(int(b)<<i for i,b in enumerate(w)) for w in (word[:n],word[n:])]
    old=common_reset.ties
    common_reset.ties=lambda gap:groups()
    common_reset.TIME=12
    try:
        result=common_reset.solve(fits,bits,11,-1,(),(0,0),WIDTH)
    finally:
        common_reset.ties=old
    if "key" in result:
        deck,classes=result["key"]
        lengths=[len(replay(r,deck,classes)[0]) for r in rows]
        assert all(a>=b for a,b in zip(lengths,WIDTH,strict=True))
        result["frozen_suffix_hits"]=[a-b for a,b in zip(lengths,WIDTH,strict=True)]
    return result


def run(rows,seeds):
    tied,moves=candidates()
    eyes=np.asarray(list(itertools.chain.from_iterable(r[:n] for r,n in zip(rows,WIDTH))),np.int16)
    outcomes=[]
    for i in range(seeds):
        start,best,word=search(eyes,tied,moves,608000+i)
        outcome=dict(seed=608000+i,initial=list(map(int,start)),best=list(map(int,best)),
                     schedule=list(map(int,word)))
        if tuple(best)==(0,0):
            outcome["exact"]=exact(rows,word)
        outcomes.append(outcome)
    return outcomes


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    source=ROOT/"data/corpus.json"
    raw=json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    rows=[raw[p][25:] for p in ("W1","E2")]
    assert rows[0][0]!=rows[1][0]
    synthetic,truth,key=plant()
    tied,_=candidates()
    packed=np.asarray(synthetic[0][:73]+synthetic[1][:81],np.int16)
    assert score(packed,tied,truth)==(0,0)
    known=exact(synthetic,truth)
    assert "key" in known
    cases={"plant":run(synthetic,SEEDS),"target":run(rows,SEEDS),
           "renamed":run([[(17*x+5)%83 for x in r] for r in synthetic],2)}
    for first,second in zip(cases["plant"],cases["renamed"]):
        assert first["initial"]==second["initial"] and first["best"]==second["best"]
        assert first["schedule"]==second["schedule"]
    output=dict(hashes={p.name:digest(p) for p in (source,Path(__file__),HERE/"FRESH_PLAN.md",
                                                  HERE/"symbolic_tails.py",HERE/"common_reset.py")},
                coordinates="zero-based header-inclusive; schedules relative to raw25",
                groups=groups(),width=WIDTH,cap=CAP,known=known,plant_key=key,results=cases)
    (HERE/"fresh.json").write_text(json.dumps(output,separators=(",",":"))+"\n",encoding="utf-8")
    for name,out in cases.items():
        print(name,[(x["initial"],x["best"],x.get("exact",{}).get("status")) for x in out])


if __name__=="__main__":
    main()
