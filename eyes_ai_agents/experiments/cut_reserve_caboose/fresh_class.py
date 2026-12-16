import itertools
import json
import math
from pathlib import Path

import numpy as np
from numba import njit

from fresh import CAP, HERE, K, N, ROOT, SEEDS, WIDTH, candidates, digest, exact, plant


@njit
def score(eyes, tied, word, flags):
    frames=np.empty((154,39),np.int16)
    hits=np.zeros((83,83),np.int16)
    totals=np.zeros(83,np.int16)
    peaks=np.zeros(83,np.int16)
    deck=np.arange(83,dtype=np.int16)
    work=deck.copy()
    for t in range(154):
        if t==73:
            for i in range(83):
                deck[i]=i
        eye=eyes[t]
        totals[eye]+=1
        for h in range(39):
            card=deck[h]
            frames[t,h]=card
            if flags[h]==word[t]:
                hits[eye,card]+=1
                peaks[eye]=max(peaks[eye],hits[eye,card])
        for j in range(83):
            cut=121-j if word[t] and j>=39 else j
            work[j]=deck[(cut+44)%83]
        deck,work=work,deck
    miss=0
    for j in range(83):
        miss+=totals[j]-peaks[j]
    tie=0
    for group in tied:
        best=1000
        for h in range(39):
            if flags[h]!=word[group[0]]:
                continue
            cost=0
            for i,t in enumerate(group):
                x=eyes[t]
                cost+=peaks[x]-hits[x,frames[t,h]]
                for k in range(i):
                    other=group[k]
                    cost+=(eyes[other]==x)!=(frames[other,h]==frames[t,h])
            best=min(best,cost)
        tie+=10 if best==1000 else best
    return miss,tie


@njit
def optimize(eyes,tied,moves,seed,start):
    np.random.seed(seed)
    word=start.copy()
    flags=np.random.randint(0,2,39)
    m,h=score(eyes,tied,word,flags)
    initial=m,h
    best=m,h
    best_word=word.copy()
    best_flags=flags.copy()
    current=5*m+2*h
    best_score=current
    for t in range(80000):
        if best_score==0:
            break
        pick=np.random.randint(0,len(moves)+39)
        if pick<len(moves):
            for x in moves[pick]:
                if x>=0:
                    word[x]^=1
        else:
            flags[pick-len(moves)]^=1
        m,h=score(eyes,tied,word,flags)
        value=5*m+2*h
        temperature=7.0*(1-(t%20000)/20000)+0.35
        if value<=current or np.random.random()<math.exp((current-value)/temperature):
            current=value
            if current<best_score:
                best_score=current
                best=m,h
                best_word=word.copy()
                best_flags=flags.copy()
        elif pick<len(moves):
            for x in moves[pick]:
                if x>=0:
                    word[x]^=1
        else:
            flags[pick-len(moves)]^=1
        if (t+1)%20000==0:
            word=best_word.copy()
            flags=best_flags.copy()
            current=best_score
    return initial,best,best_word,best_flags


def literal(rows,word,flags):
    by_eye=[{} for _ in range(N)]
    frame=[]
    pos=0
    for row,width in zip(rows,WIDTH,strict=True):
        deck=list(range(N))
        for eye in row[:width]:
            frame.append(tuple(deck[:K]))
            for h in range(K):
                if flags[h]==word[pos]:
                    s=deck[h]
                    by_eye[eye][s]=1+by_eye[eye].get(s,0)
            deck=deck[-K:]+deck[:-K]
            if word[pos]:
                deck[K:]=deck[K:][::-1]
            pos+=1
    peaks=[max(v.values(),default=0) for v in by_eye]
    return pos-sum(peaks)


def main():
    source=ROOT/"data/corpus.json"
    raw=json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    oldpath=HERE/"fresh.json"
    earlier=json.loads(oldpath.read_bytes())
    assert earlier["hashes"]["corpus.json"]==digest(source)
    synthetic,word,key=plant()
    rows=[raw[p][25:] for p in ("W1","E2")]
    tied,moves=candidates()
    eye=lambda a:np.asarray(list(itertools.chain.from_iterable(r[:n] for r,n in zip(a,WIDTH))),np.int16)
    assert score(eye(synthetic),tied,word,np.asarray(key[1]))==(0,0)
    outcomes={}
    for name,data in (("plant",synthetic),("target",rows)):
        result=[]
        for old in earlier["results"][name]:
            start=np.asarray(old["schedule"],np.int8)
            before,after,bits,flags=optimize(eye(data),tied,moves,old["seed"]+1000,start)
            assert literal(data,bits,flags)==after[0]
            entry=dict(seed=old["seed"]+1000,initial=list(map(int,before)),best=list(map(int,after)),
                       schedule=list(map(int,bits)),flags=list(map(int,flags)))
            if tuple(after)==(0,0):
                entry["exact"]=exact(data,bits)
            result.append(entry)
        outcomes[name]=result
        print(name,[(x["initial"],x["best"],x.get("exact",{}).get("status")) for x in result],flush=True)
    receipt=dict(hashes={p.name:digest(p) for p in
                         (source,oldpath,Path(__file__),HERE/"fresh.py",
                          HERE/"FRESH_CLASS_PLAN.md")},
                 coordinates="zero-based header-inclusive; schedules relative to raw25",
                 proposals=80000,results=outcomes)
    (HERE/"fresh_class.json").write_text(json.dumps(receipt,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

