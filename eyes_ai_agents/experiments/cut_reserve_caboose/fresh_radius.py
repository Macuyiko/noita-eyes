import itertools
import json
from pathlib import Path

import numpy as np
from numba import njit

from fresh import HERE, ROOT, WIDTH, candidates, digest, exact, plant
from fresh_class import score


@njit
def neighbors(eyes,tied,moves,start,classes):
    n=len(moves)+39
    best=100000
    best_word=start.copy()
    best_flags=classes.copy()
    zeros=[]
    histogram=np.zeros(3000,np.int64)
    word=start.copy()
    flags=classes.copy()

    def flip(i):
        if i<len(moves):
            for p in moves[i]:
                if p>=0:
                    word[p]^=1
        else:
            flags[i-len(moves)]^=1

    def record(i,j):
        nonlocal best,best_word,best_flags
        m,h=score(eyes,tied,word,flags)
        v=5*m+2*h
        histogram[min(v,2999)]+=1
        if v<best:
            best=v
            best_word=word.copy()
            best_flags=flags.copy()
        if v==0:
            zeros.append((i,j))

    record(-1,-1)
    for i in range(n):
        flip(i)
        record(i,-1)
        for j in range(i+1,n):
            flip(j)
            record(i,j)
            flip(j)
        flip(i)
    return best,best_word,best_flags,zeros,histogram


def main():
    source=ROOT/"data/corpus.json"
    receipt=HERE/"fresh_class.json"
    prior=json.loads(receipt.read_bytes())
    assert prior["hashes"]["corpus.json"]==digest(source)
    raw=json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    synthetic,_,_=plant()
    tied,moves=candidates()
    n=len(moves)+39
    expected=1+n+n*(n-1)//2
    output={}
    for name,rows in (("plant",synthetic),("target",[raw[p][25:] for p in ("W1","E2")])):
        inputs=sorted(prior["results"][name],key=lambda x:(5*x["best"][0]+2*x["best"][1],x["seed"]))[:3]
        eyes=np.asarray(list(itertools.chain.from_iterable(r[:n] for r,n in zip(rows,WIDTH))),np.int16)
        results=[]
        for c in inputs:
            original=np.asarray(c["schedule"],np.int8)
            flags=np.asarray(c["flags"],np.int8)
            assert list(score(eyes,tied,original,flags))==c["best"]
            best,w,f,z,hist=neighbors(eyes,tied,moves,original,flags)
            assert sum(hist)==expected and score(eyes,tied,w,f)[0]*5+score(eyes,tied,w,f)[1]*2==best
            r=dict(seed=c["seed"],minimum=int(best),tested=expected,
                   best=list(map(int,score(eyes,tied,w,f))),
                   zero_edits=[list(map(int,p)) for p in z])
            if z:
                answers=[]
                for i,j in z:
                    schedule=original.copy()
                    classes=flags.copy()
                    for k in (i,j):
                        if k<0:
                            continue
                        if k<len(moves):
                            for pos in moves[k]:
                                if pos>=0:
                                    schedule[pos]^=1
                        else:
                            classes[k-len(moves)]^=1
                    assert score(eyes,tied,schedule,classes)==(0,0)
                    answers.append(exact(rows,schedule))
                r["physical"]=answers
            results.append(r)
        output[name]=results
        print(name,[(r["seed"],r["minimum"],len(r["zero_edits"])) for r in results],flush=True)
    report=dict(hashes={p.name:digest(p) for p in
                        (source,receipt,Path(__file__),HERE/"fresh.py",HERE/"fresh_class.py",
                         HERE/"FRESH_RADIUS_PLAN.md")},
                coordinates="zero-based header-inclusive schedules relative raw25",
                variables=n,per_seed=expected,results=output)
    (HERE/"fresh_radius.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
