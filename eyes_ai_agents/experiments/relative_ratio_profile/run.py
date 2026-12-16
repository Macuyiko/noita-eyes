"""Profile the meaning table and search arbitrary physical rank charts."""
import hashlib
import json
import random
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.relative_rank_feedback.run import plant
from experiments.relative_rank_feedback.audit import BOOKS,read_book

CORPUS=ROOT/"data/corpus.json"
PRIOR=ROOT/"experiments/chart_free_relative_source/result.json"
P=83
INV=np.array([0,*[pow(k,-1,P) for k in range(1,P)]],dtype=np.int16)
MOVES=np.array(list(combinations(range(2,P),2)),dtype=np.int16)
PROPOSALS=250_000
BLIND_SEEDS=16


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit(inline="always")
def relative(q,a,b,c):
    return (q[c]-q[b])*INV[(q[b]-q[a])%83]%83


@njit
def state(q,events,alphabet):
    counts=np.zeros((83,alphabet),dtype=np.int16)
    codes=np.empty(len(events),dtype=np.int16)
    maximum=np.zeros(83,dtype=np.int16)
    for i,(a,b,c,x) in enumerate(events):
        j=relative(q,a,b,c)
        codes[i]=j
        counts[j,x]+=1
        maximum[j]=max(maximum[j],counts[j,x])
    return counts,codes,maximum,maximum.sum()


@njit
def exchange(q,events,indices,a,b,table,codes,maximum):
    old=q[a]
    q[a]=q[b]
    q[b]=old
    delta=0
    for i in indices:
        if i<0:
            break
        x,y,z,letter=events[i]
        prior=codes[i]
        current=relative(q,x,y,z)
        if current==prior:
            continue
        codes[i]=current
        prev_best=maximum[prior]
        old_count=table[prior,letter]
        table[prior,letter]-=1
        if old_count==prev_best:
            best=0
            for v in table[prior]:
                best=max(best,v)
            maximum[prior]=best
            delta+=best-prev_best
        prev_best=maximum[current]
        table[current,letter]+=1
        if table[current,letter]>prev_best:
            maximum[current]=table[current,letter]
            delta+=1
    return delta


@njit(parallel=True)
def anneal(events,affected,alphabet,charts,seeds):
    found=np.empty_like(charts)
    scores=np.zeros((len(charts),3),dtype=np.int32)
    for start in prange(len(charts)):
        np.random.seed(seeds[start])
        q=charts[start].copy()
        tab,codes,top,score=state(q,events,alphabet)
        best=score
        scores[start,0]=score
        found[start]=q
        for tick in range(PROPOSALS):
            at=np.random.randint(len(MOVES))
            a,b=MOVES[at]
            gain=exchange(q,events,affected[at],a,b,tab,codes,top)
            heat=2.5*(.08**(tick/PROPOSALS))
            if gain>=0 or np.random.random()<np.exp(gain/heat):
                score+=gain
                scores[start,2]+=1
                if score>best:
                    best=score
                    found[start]=q
            else:
                exchange(q,events,affected[at],a,b,tab,codes,top)
        scores[start,1]=best
    return found,scores


@njit(parallel=True)
def steepest(events,affected,alphabet,charts):
    final=np.empty_like(charts)
    details=np.zeros((len(charts),65,3),dtype=np.int16)
    for start in prange(len(charts)):
        q=charts[start].copy()
        tab,codes,top,initial=state(q,events,alphabet)
        details[start,0,2]=initial
        for tick in range(64):
            growth=0
            move=-1
            for i in range(len(MOVES)):
                a,b=MOVES[i]
                value=exchange(q,events,affected[i],a,b,tab,codes,top)
                exchange(q,events,affected[i],a,b,tab,codes,top)
                if value>growth:
                    growth,move=value,i
            if move<0:
                break
            a,b=MOVES[move]
            exchange(q,events,affected[move],a,b,tab,codes,top)
            details[start,tick+1]=np.array([a,b,growth],dtype=np.int16)
        final[start]=q
    return final,details


def cells(rows,text):
    return [(row[i-2],row[i-1],row[i],c) for row,known in zip(rows,text,strict=True)
            for i,c in enumerate(known,4)]


def setup(rows,text):
    chosen=sorted(set(cells(rows[:7],text[:7])))
    alphabet=sorted({f for _,_,_,f in chosen})
    coded=np.array([(*r,alphabet.index(f)) for *r,f in chosen],dtype=np.int16)
    by_label={x:{j for j,(*r,f) in enumerate(chosen) if x in r} for x in range(P)}
    indexes=[sorted(by_label[a]|by_label[b]) for a,b in MOVES]
    incidence=np.full((len(MOVES),max(map(len,indexes))),-1,dtype=np.int16)
    for i,ids in enumerate(indexes):
        incidence[i,:len(ids)]=ids
    return chosen,alphabet,coded,incidence


def evaluate(records,reserved,q,truth):
    collection={}
    for a,b,c,letter in records:
        z=(q[c]-q[b])*pow((q[b]-q[a])%P,-1,P)%P
        collection.setdefault(z,Counter())[letter]+=1
    table={z:min(ctr,key=lambda f:(-ctr[f],f)) for z,ctr in collection.items()}
    score=sum(collection[z][f] for z,f in table.items())
    hits=sum(table.get((q[c]-q[b])*pow((q[b]-q[a])%P,-1,P)%P)==f for a,b,c,f in reserved)
    return dict(chart=q,chart_sha256=sha(bytes(q)),score=score,reserve=hits,
                equal_ranks=None if truth is None else sum(a==b for a,b in zip(q,truth,strict=True)),
                table_sha256=sha(json.dumps(sorted(table.items())).encode()))


def experiment(name,rows,text,chart,seed,local):
    truth=None
    if chart is not None:
        truth=[(x-chart[0])*pow((chart[1]-chart[0])%P,-1,P)%P for x in chart]
    chosen,alphabet,events,incidence=setup(rows,text)
    reserve=cells(rows[7:],text[7:])
    initial=[[0,1,*random.Random(seed+i).sample(range(2,83),81)] for i in range(BLIND_SEEDS)]
    charts,scores=anneal(events,incidence,len(alphabet),np.array(initial,dtype=np.int16),
                         np.arange(seed,seed+BLIND_SEEDS,dtype=np.int64))
    blind=[]
    for i,q in enumerate(charts):
        outcome=evaluate(chosen,reserve,q.tolist(),truth)
        assert outcome["score"]==scores[i,1]
        blind.append(dict(initial=initial[i],seed=seed+i,metrics=scores[i].tolist(),**outcome))
    best=max(blind,key=lambda x:x["score"])
    out=dict(train=len(chosen),reserve=len(reserve),blind=blind,truth=truth)
    if local:
        starts=[]
        for radius in (1,2,4,8,16):
            for step in range(4):
                selected=random.Random(seed+radius*101+step).sample(range(2,83),2*radius)
                q=truth.copy()
                for a,b in zip(selected[::2],selected[1::2],strict=True):
                    q[a],q[b]=q[b],q[a]
                starts.append((radius,selected,q))
        near,log=steepest(events,incidence,len(alphabet),
                           np.array([r[2] for r in starts],dtype=np.int16))
        out["near"]=[]
        for i,q in enumerate(near):
            radius,swaps,original=starts[i]
            outcome=evaluate(chosen,reserve,q.tolist(),truth)
            steps=[item.tolist() for item in log[i,1:] if item[2]]
            assert outcome["score"]==log[i,0,2]+sum(item[2] for item in steps)
            out["near"].append(dict(radius=radius,initial=original,swaps=swaps,
                                    initial_score=int(log[i,0,2]),steps=steps,**outcome))
        out["planted"]=evaluate(chosen,reserve,truth,truth)
    print(name,"blind",best["score"],len(chosen),best["equal_ranks"],best["reserve"],
          "near",[(r,sum(a["equal_ranks"]==83 for a in out.get("near",[]) if a["radius"]==r))
                  for r in (1,2,4,8,16)],flush=True)
    return out


def main():
    set_num_threads(12)
    raw=json.loads(CORPUS.read_bytes())
    target=[raw["full"][n] for n in raw["names"]]
    prior=json.loads(PRIOR.read_bytes())
    original=prior["plants"]["ratio"]
    assert target==prior["target"] and sum(map(len,target))==1036
    ref=read_book(ROOT/BOOKS["en"],"spaces")
    second_chart=random.Random(114551).sample(range(P),P)
    second_rows,second_plain=plant(ref,target,second_chart,"ratio",1,311_500,114552)
    fixtures={
        "plant-first":dict(rows=original["rows"],text=original["truth"]["plaintext"],chart=original["chart"]),
        "plant-second":dict(rows=second_rows,text=second_plain["plaintext"],chart=second_chart),
    }
    output={}
    for j,(name,x) in enumerate(fixtures.items()):
        output[name]=experiment(name,**x,seed=114570+1000*j,local=True)
    gate=all(any(e["equal_ranks"]==83 and e["reserve"]==x["reserve"] for e in x["blind"])
             for x in output.values())
    if gate:
        for name,case in prior["sources"].items():
            family,language,mode=name.split("-")
            if family=="ratio":
                text=read_book(ROOT/BOOKS[language],mode)
                for i,w in enumerate(case["witnesses"]):
                    plain=[text[s:s+len(r)-4] for s,r in zip(w["starts"],target,strict=True)]
                    output[f"{name}-{i}"]=experiment(f"{name}-{i}",target,plain,None,114800+10*i,False)
    result=dict(gate=gate,results=output,fixtures=fixtures,proposals=PROPOSALS,seeds=BLIND_SEEDS,
                hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
                        (CORPUS,PRIOR,Path(__file__),ROOT/BOOKS["en"],
                         ROOT/"experiments/relative_rank_feedback/run.py",
                         ROOT/"experiments/relative_rank_feedback/audit.py")})
    (HERE/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
