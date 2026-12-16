"""Class-blind ciphertext sieve for a seeded two-root, two-row program."""
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from numba import njit

ROOT=Path(__file__).resolve().parents[1]
BASE=1569283200
SIZE=1024


def key(seed):
    r=[seed]
    for _ in range(30):r.append(r[-1]*16807%2147483647)
    r+=r[:3]
    def draw():
        r.append((r[-31]+r[-3])&0xffffffff)
        return r[-1]>>1
    while len(r)<344:draw()
    decks=[]
    for _ in range(3):
        a=list(range(83))
        for i in range(82,0,-1):
            j=draw()%(i+1)
            a[i],a[j]=a[j],a[i]
        decks.append(a)
    return decks


def setup(rows,k):
    *roots,move=k
    n=len(move)
    times=np.full(n,100000,dtype=np.int64)
    for side,row in rows:
        positions=np.argsort(roots[side])
        for t,c in enumerate(row):
            h=positions[c]
            times[h]=min(times[h],t)
            positions=np.asarray(move)[positions]
    cycles=[]
    seen=set()
    for i in range(n):
        if i in seen:continue
        seq=[]
        while i not in seen:
            seq.append(i)
            seen.add(i)
            i=move[i]
        cycles.append(seq)
    return times,np.array(sum(cycles,[])),np.cumsum(np.array([0]+[len(c) for c in cycles])),np.array(move)


@njit
def sieve(times,order,ends,move):
    n=len(move)
    forced=np.zeros(n,np.bool_)
    pairs=[]
    for a in range(n):
        for b in range(a+1,n):
            for i in range(len(ends)-1):
                start,stop=ends[i],ends[i+1]
                last=-1000000
                for j in range(start,stop):
                    h=order[j]
                    if h==a or h==b:last=j-(stop-start)
                for j in range(start,stop):
                    h=order[j]
                    # If the baseline card has met neither endpoint on a prior step,
                    # its observed output fixes the read slot regardless of classes.
                    forced[h]=times[h]<100000 and times[h]<j-last
                    if h==a or h==b:last=j
            ok=True
            for h in range(n):
                if not forced[h] or not forced[move[h]]:continue
                alt=b if h==a else a if h==b else h
                if forced[move[alt]]:
                    ok=False
                    break
            if ok:pairs.append((a,b))
    return pairs


def cycle_count(times,order,ends,move):
    n=len(move)
    bad=[]
    for i in range(len(ends)-1):
        cycle=order[ends[i]:ends[i+1]]
        if any(times[h]<100000 and times[move[h]]<100000 for h in cycle):
            bad.append(len(cycle))
    if len(bad)>2:return 0
    if len(bad)==2:return bad[0]*bad[1]
    total=n*(n-1)//2
    if not bad:return total
    other=n-bad[0]
    return total-other*(other-1)//2


def small_audit():
    rng=random.Random(301489)
    for _ in range(24):
        n=6
        k=[rng.sample(range(n),n) for _ in range(3)]
        rows=[(s,[rng.randrange(n) for _ in range(7)]) for s in (0,1,1)]
        got=set(sieve(*setup(rows,k)))
        for a in range(n):
            for b in range(a+1,n):
                forced=set()
                for s,row in rows:
                    paths=[{k[s].index(c)} for c in range(n)]
                    for c in row:
                        if len(paths[c])==1:forced.update(paths[c])
                        paths=[{k[2][q] for h in subset for q in
                                ([a,b] if h in (a,b) else [h])} for subset in paths]
                # Paths may reconverge only if both rows send a multi-slot set
                # into one slot, impossible because each row is a permutation.
                ok=all(k[2][h] not in forced or k[2][b if h==a else a if h==b else h] not in forced for h in forced)
                assert ((a,b) in got)==ok


def simulate(k,shapes):
    *roots,move=k
    rng=random.Random(1489)
    a,b=7,28
    heads=[]
    for h in rng.sample(range(83),83):
        if h in (a,b) or move[h]==h or move[h] in heads or any(move[x]==h for x in heads):continue
        heads.append(h)
    assert len(heads)>=18
    rows=[]
    for side,shape in shapes:
        deck=roots[side].copy()
        row=[]
        for _ in shape:
            h=rng.choice(heads)
            row.append(deck[h])
            if heads.index(h)%2:deck[a],deck[b]=deck[b],deck[a]
            nxt=deck.copy()
            for i,c in enumerate(deck):nxt[move[i]]=c
            deck=nxt
        assert all(x!=y for x,y in zip(row,row[1:]))
        rows.append((side,row))
    return rows,(a,b)


def digest(x):
    return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()


def run():
    small_audit()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    result={}
    for start in (0,1):
        target=[(int(name[0]=='W'),r[start:]) for name,r in rows.items()]
        plant,pair=simulate(key(BASE+137),target)
        cases={'target':target,'rename':[(s,[(v+17)%83 for v in r]) for s,r in target],'plant':plant}
        report={}
        for name,data in cases.items():
            kept={}
            cyclePairs=0
            cycleSeeds=0
            for seed in range(BASE,BASE+SIZE):
                args=setup(data,key(seed))
                pre=cycle_count(*args)
                cyclePairs+=pre
                cycleSeeds+=bool(pre)
                if not pre:continue
                pairs=sieve(*args)
                assert len(pairs)<=pre
                if pairs:kept[seed]=pairs
            if name=='plant':assert pair in kept[BASE+137]
            report[name]=dict(cycleSeeds=cycleSeeds,cyclePairs=cyclePairs,dataHash=digest(data),count=sum(map(len,kept.values())),seeds=len(kept),survivors=kept)
            print(start,name,len(kept),report[name]['count'],flush=True)
        result[start]=report
    result.update(base=BASE,size=SIZE,plantKeyHash=digest(key(BASE+137)),corpusHash=hashlib.sha256(corpus.read_bytes()).hexdigest(),scriptHash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))


if __name__=='__main__':run()
