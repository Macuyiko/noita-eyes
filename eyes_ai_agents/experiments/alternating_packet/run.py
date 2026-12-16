import itertools
import json
import math
import random
from collections import Counter, deque
from hashlib import sha256
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/"data/corpus.json"
N=83
KEYS=[(a,b) for a in range(1,N) for b in range(N)]


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def shuffle(deck,h,mode):
    pile=deque()
    for j,x in enumerate(deck[:h+1]):
        if (j+mode)%2:
            pile.append(x)
        else:
            pile.appendleft(x)
    return list(pile)+deck[h+1:]


def table(mode):
    inv=np.empty((N,N),np.int16)
    for h in range(N):
        order=shuffle(list(range(N)),h,mode)
        assert sorted(order)==list(range(N))
        for pos,old in enumerate(order):
            inv[h,old]=pos
        assert [order[int(inv[h,j])] for j in range(N)]==list(range(N))
    return inv


@njit
def decode(flat,panels,ends,a,b,updates):
    inverse=1
    while (a*inverse)%83!=1:
        inverse+=1
    positions=np.zeros(83,np.int16)
    ranks=np.zeros(len(flat),np.int16)
    current=-1
    counts=np.zeros(83,np.int16)
    first41=-1
    used=0
    for t in range(len(flat)):
        if panels[t]!=current:
            current=panels[t]
            for j in range(83):
                positions[j]=(inverse*(j-b))%83
        h=positions[flat[t]]
        ranks[t]=h
        if not ends[t]:
            if not counts[h]:
                used+=1
                if used==42:
                    first41=t
            counts[h]+=1
        for j in range(83):
            positions[j]=updates[h,positions[j]]
    return used,first41,ranks


def flatten(rows,external):
    values=[]
    panel=[]
    reserve=[]
    for j,row in enumerate(rows.values()):
        for i in range(external,len(row)):
            values.append(row[i])
            panel.append(j)
            reserve.append(i>=2*len(row)//3)
    return [np.asarray(v,dtype=np.int16) for v in (values,panel,reserve)]


def replay(rows,external,key,mode):
    out={}
    for p,row in rows.items():
        deck=[(key[0]*i+key[1])%N for i in range(N)]
        ranks=[]
        for eye in row[external:]:
            h=deck.index(eye)
            ranks.append(h)
            deck=shuffle(deck,h,mode)
        out[p]=ranks
    return out


def scan(rows,external,mode,truth=None):
    flat,panel,reserve=flatten(rows,external)
    updates=table(mode)
    support=[]
    first=[]
    best=None
    for a,b in KEYS:
        count,t,ranks=decode(flat,panel,reserve,a,b,updates)
        support.append(int(count))
        first.append(int(t))
        if best is None or count<best[0]:
            best=(count,a,b,ranks.copy())
    count,a,b,ranks=best
    count=int(count)
    decoded=replay(rows,external,(a,b),mode)
    assert list(itertools.chain.from_iterable(decoded.values()))==ranks.tolist()
    known={int(x) for x,flag in zip(ranks,reserve) if not flag}
    test=[int(x) for x,flag in zip(ranks,reserve) if flag]
    result=dict(minimum=count,selected=(a,b),support_histogram=sorted(Counter(support).items()),
                keys_at_41=[KEYS[i] for i,k in enumerate(support) if k<=41],
                earliest_42_counts=sorted(Counter(first).items()),
                selected_train_support=sorted(known),reserved_hits=sum(x in known for x in test),
                reserved_size=len(test),decoded=decoded,
                support_sha256=sha256(bytes(support)).hexdigest())
    if truth is not None:
        result["rank_correct"]=int(sum(x==y for x,y,flag in zip(ranks,truth,reserve) if flag))
        result["gate"]=result["rank_correct"]>=math.ceil(.9*len(test))
    return result


def plant(shape,mode,external,index):
    rng=random.Random(609000+100*mode+10*external+index)
    key=rng.choice(KEYS)
    active=rng.sample(range(N),37)
    rows={}
    plain=[]
    for p,row in shape.items():
        deck=[(key[0]*i+key[1])%N for i in range(N)]
        out=[rng.randrange(N)] if external else []
        for _ in range(len(row)-external):
            h=rng.choice(active)
            plain.append(h)
            out.append(deck[h])
            deck=shuffle(deck,h,mode)
        rows[p]=out
    decoded=replay(rows,external,key,mode)
    assert list(itertools.chain.from_iterable(decoded.values()))==plain
    native=decode(*flatten(rows,external),*key,table(mode))
    assert native[2].tolist()==plain and native[0]<=37
    result=scan(rows,external,mode,plain)
    return dict(key=key,active=active,fit=result)


def main():
    rows=json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    control_path=ROOT/"experiments/isomorph_redundancy/controls.json"
    record=json.loads(control_path.read_bytes())[0]
    assert record["status"]=="ADMITTED"
    control=record["full"]
    for p,row in rows.items():
        assert Counter(row)==Counter(control[p])
        assert Counter(zip(row,row[1:]))==Counter(zip(control[p],control[p][1:]))
    outcomes=[]
    for mode,external in itertools.product(range(2),range(2)):
        positives=[plant(rows,mode,external,i) for i in range(2)]
        gate=all(p["fit"]["gate"] for p in positives)
        result=dict(mode=mode,external=external,plants=positives,gate=gate)
        if gate:
            result["actual"]=scan(rows,external,mode)
            result["control"]=scan(control,external,mode)
        outcomes.append(result)
        print(mode,external,"plant",[(p["fit"]["minimum"],p["fit"]["rank_correct"],
                                     p["fit"]["reserved_size"]) for p in positives],
              "actual",result.get("actual",{}).get("minimum"),flush=True)
    output=dict(hashes={p.name:digest(p) for p in (SOURCE,control_path,Path(__file__),HERE/"PLAN.md")},
                coordinates="zero-based header-inclusive prefix floor2n/3, raw0 framing explicit",
                control_seed=record["seed"],keys=len(KEYS),results=outcomes)
    (HERE/"result.json").write_text(json.dumps(output,separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
