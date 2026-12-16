"""Necessary local tests for unknown auxiliary labels in a disjoint-pair pivot deck."""
from collections import Counter
from itertools import product,combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
CAP=200000


def pattern(text):
    chart={}
    return tuple(chart.setdefault(x,len(chart)) for x in text)


@njit
def search(t,used,pivot,left,right,word,code,chart,owner,visits,cap):
    if t==len(code):return 1
    if visits[0]>=cap:return -1
    visits[0]+=1
    symbol=code[t]
    for station in range(min(used+1,6)-1,-1,-1):
        a,b=left[station],right[station]
        edge=min(a,b)*13+max(a,b)
        if chart[symbol]>=0 and chart[symbol]!=edge:continue
        if owner[edge]>=0 and owner[edge]!=symbol:continue
        fresh=chart[symbol]<0
        chart[symbol]=edge
        owner[edge]=symbol
        left[station],right[station]=b,pivot
        word[t]=station
        res=search(t+1,max(used,station+1),a,left,right,word,code,chart,owner,visits,cap)
        if res!=0:return res
        left[station],right[station]=a,b
        if fresh:
            chart[symbol]=-1
            owner[edge]=-1
    return 0


def replay(word,deck):
    deck=deck.copy()
    out=[]
    for h in word:
        i,j=2*h+1,2*h+2
        out.append(tuple(sorted((deck[i],deck[j]))))
        deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
    return out


def solve(seq):
    word=np.zeros(len(seq),dtype=np.int64)
    count=np.array([0])
    result=search(0,0,0,np.arange(1,13,2),np.arange(2,13,2),word,np.array(seq),
                  np.full(len(seq),-1),np.full(169,-1),count,CAP)
    if result==1:assert pattern(replay(word,list(range(13))))==seq
    return int(result),int(count[0])


def main():
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1430)
    for _ in range(60):
        commands=rng.choices(range(6),k=12)
        seq=pattern(replay(commands,rng.sample(range(13),13)))
        assert solve(seq)[0]==1
    # Independent exhaustive literal enumeration on short exact patterns.
    patterns={pattern(replay(w,list(range(13)))) for w in product(range(6),repeat=6)}
    def partitions(w):
        if len(w)==6:
            yield tuple(w)
        else:
            for value in range(max(w,default=-1)+2):yield from partitions(w+[value])
    for seq in partitions([]):assert solve(seq)[0]==int(seq in patterns)
    forks=[(p,i,row[i],row[i+1]) for p,row in rows.items() for i in range(len(row)-2) if row[i]==row[i+2]]
    assert len(forks)==5 and len({v for _,_,a,b in forks for v in (a,b)})==10
    candidates=[set(z) for z in product(*[(a,b) for _,_,a,b in forks])]
    cache={}
    cuts=[]
    census=[]
    for n in range(3,16):
        for p,row in rows.items():
            for i in range(len(row)-n+1):
                text=row[i:i+n]
                affected=[u for u in candidates if u.isdisjoint(text)]
                if not affected:continue
                seq=pattern(text)
                if seq not in cache:cache[seq]=solve(seq)
                if cache[seq][0]==0:
                    cuts.append(dict(panel=p,start=i,end=i+n,seq=text,removed=len(affected),nodes=cache[seq][1]))
                    candidates=[u for u in candidates if not u.isdisjoint(text)]
        census.append((n,len(candidates)))
        if not candidates:break
    # A seven-tick word uses at most seven stations, so enumerate every
    # possible station-equality pattern, including the case of seven stations.
    def words(prefix):
        if len(prefix)==7:
            yield prefix
        else:
            for h in range(max(prefix,default=-1)+2):
                yield from words(prefix+(h,))
    seven=list(words(()))
    assert len(seven)==877
    forbidden=(0,1,2,0,3,4,2)
    assert all(pattern(replay(word,list(range(15))))!=forbidden for word in seven)
    witness_windows=[(p,i,i+3) for p,i,a,b in forks]+[('E2',47,54),('E2',82,89)]
    support=[set(rows[p][a:b]) for p,a,b in witness_windows]
    assert all(x.isdisjoint(y) for x,y in combinations(support,2))
    assert all(pattern(rows[p][a:b])==forbidden for p,a,b in witness_windows[-2:])
    all_motifs=[set(row[i:i+7]) for row in rows.values() for i in range(len(row)-6)
                if pattern(row[i:i+7])==forbidden]+support
    cover=next(choice for choice in product(*[sorted(x) for x in support])
               if all(not set(choice).isdisjoint(m) for m in all_motifs))
    # Boundary witness from a depth-first fit to W3 only; one extra command
    # uses one slot from each of the first two stations. All 15 outputs normal.
    edges=[(1,2),(3,4),(5,6),(7,8),(9,10),(11,12),(2,3)]
    word=[1,0,6,0,1,1,0,0,0,2,2,2,3,6,0]
    deck=list(range(13))
    chart={}
    for h,c in zip(word,rows['W3'][76:91],strict=True):
        i,j=edges[h]
        edge=tuple(sorted((deck[i],deck[j])))
        assert chart.setdefault(c,edge)==edge
        deck[0],deck[i],deck[j]=deck[i],deck[j],deck[0]
    assert len(set(chart.values()))==len(chart)
    boundary=dict(edges=edges,initial=list(range(13)),word=word,chart=chart)
    out=dict(bridge_W3=boundary,disjoint_windows=witness_windows,motif_cover=cover,seven_station_words=len(seven),forks=forks,cuts=cuts,census=census,candidates=[sorted(z) for z in candidates],cap=CAP,
             counts=dict(Counter(str(r[0]) for r in cache.values())),controls='60 physical length12 plus all length6 equality patterns; actual exposed',
             coords='raw0 inclusive header; half-open, separate private state per window, arbitrary auxiliary action',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
    print(census,cuts,out['counts'],flush=True)


if __name__=='__main__':main()
