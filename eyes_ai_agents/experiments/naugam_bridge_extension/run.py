"""Exact completion of unseen bridge cards in both time directions."""
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def turn(deck,h,d,s):
    p=len(deck)
    out=deck[h]
    j=(h+d)%p
    deck=deck.copy()
    deck[h],deck[j]=deck[j],deck[h]
    return deck[-s:]+deck[:-s] if s else deck,out


def decode(deck,seq,d,s,k):
    a=deck.copy()
    heads=[]
    for eye in seq:
        h=a.index(eye)
        if h>=k:
            break
        heads.append(h)
        a,x=turn(a,h,d,s)
        assert x==eye
    return heads


@njit
def exchange(deck, inverse, a, b):
    x,y=deck[a],deck[b]
    deck[a],deck[b]=y,x
    inverse[x],inverse[y]=b,a


@njit
def dfs(seq,lengths,offsets,rot,k,deck,inverse,cursor,heads,known,used,order,counter,cap):
    counter[0]+=1
    if counter[0]>cap:
        return -1
    sides,p=deck.shape
    saved=cursor.copy()
    status=0
    valid=True
    for n in range(sides):
        while cursor[n]<lengths[n]:
            t=cursor[n]
            a=known[seq[n,t]]
            if a<0:
                break
            slot=inverse[n,a]
            if (slot+t*rot[n])%p>=k:
                valid=False
                break
            heads[n,t]=slot
            exchange(deck[n],inverse[n],slot,(slot+offsets[n])%p)
            cursor[n]+=1
        if not valid:
            break
    if valid:
        pick=-1
        best=p+1
        options=np.empty(p,np.int64)
        for n in range(sides):
            if cursor[n]==lengths[n]:
                continue
            x=seq[n,cursor[n]]
            trial=np.empty(p,np.int64)
            size=0
            for a in order:
                if used[a]:
                    continue
                good=True
                for m in range(sides):
                    t=cursor[m]
                    if t<lengths[m] and seq[m,t]==x and (inverse[m,a]+t*rot[m])%p>=k:
                        good=False
                        break
                if good:
                    trial[size]=a
                    size+=1
            if size<best:
                pick=x
                best=size
                options[:size]=trial[:size]
        if pick<0:
            return 1
        for i in range(best):
            a=options[i]
            known[pick]=a
            used[a]=True
            status=dfs(seq,lengths,offsets,rot,k,deck,inverse,cursor,heads,known,used,
                       order,counter,cap)
            if status!=0:
                return status
            known[pick]=-1
            used[a]=False
    for n in range(sides):
        while cursor[n]>saved[n]:
            cursor[n]-=1
            slot=heads[n,cursor[n]]
            exchange(deck[n],inverse[n],slot,(slot+offsets[n])%p)
    return status


class Bridge:
    def __init__(self,w,start,end,entry,word,d,s,k):
        self.w=w
        self.start=start
        self.end=end
        self.d,self.s,self.k=d,s,k
        p=len(entry)
        self.p=p
        fit=w[start:end]
        initial={x:i for i,x in enumerate(entry) if x in fit}
        self.known=np.array([initial.get(x,-1) for x in range(p)])
        assert len(word)==end-start
        origins=list(range(p))
        for h,x in zip(word,fit,strict=True):
            origins,pos=turn(origins,h,d,s)
            assert entry[pos]==x
        reverse=[(i+d+s)%p for i in range(p)]
        self.decks=np.array([reverse,origins])
        self.order=np.array(Random(50283).sample(range(p),p))
        self.word=word

    def decide(self,left,right,cap):
        assert 0<=left<=self.start and 0<=right<=len(self.w)-self.end
        seq=np.full((2,max(1,left,right)),-1,np.int64)
        seq[0,:left]=self.w[self.start-left:self.start][::-1]
        seq[1,:right]=self.w[self.end:self.end+right]
        deck=self.decks.copy()
        known=self.known.copy()
        used=np.zeros(self.p,np.bool_)
        used[known[known>=0]]=True
        counter=np.zeros(1,np.int64)
        result=dfs(seq,np.array([left,right]),np.array([-self.d,self.d]),
                   np.array([-self.s,self.s]),self.k,deck,np.argsort(deck,axis=1),
                   np.zeros(2,np.int64),seq.copy(),known,used,self.order,counter,cap)
        out=dict(status={-1:"UNKNOWN",0:"UNSAT",1:"SAT"}[result],nodes=int(counter[0]))
        if result==1:
            entry=[None]*self.p
            for x,a in enumerate(known):
                if a>=0:
                    entry[a]=x
            remain=iter(x for x,a in enumerate(known) if a<0)
            entry=[next(remain) if x is None else x for x in entry]
            out["entry"]=entry
            self.replay(left,right,entry)
        return out

    def replay(self,left,right,entry):
        p,d,s,k=self.p,self.d,self.s,self.k
        a=entry.copy()
        for t in range(self.start-1,self.start-left-1,-1):
            x=self.w[t]
            h=(a.index(x)-d-s)%p
            assert h<k
            a=a[s:]+a[:s] if s else a
            j=(h+d)%p
            a[h],a[j]=a[j],a[h]
            assert a[h]==x
        seq=self.w[self.start-left:self.end+right]
        word=decode(a,seq,d,s,k)
        assert len(word)==len(seq) and word[left:left+self.end-self.start]==self.word
        return a,word


def tiny():
    rng=Random(50205)
    for test in range(24):
        p=5
        d=rng.randrange(1,p)
        s=rng.randrange(p)
        k=3
        truth=rng.sample(range(p),p)
        heads=rng.choices(range(k),k=10)
        deck=truth.copy()
        output=[]
        for h in heads:
            deck,x=turn(deck,h,d,s)
            output.append(x)
        entry=truth.copy()
        for h in heads[:3]:
            entry,_=turn(entry,h,d,s)
        if test%2:
            j=rng.choice((0,1,2,7,8,9))
            output[j]=(output[j]+1)%p
        bridge=Bridge(output,3,7,entry,heads[3:7],d,s,k)
        for l,r in ((0,0),(0,3),(3,0),(3,3),(2,2)):
            found=False
            for other in permutations(range(p)):
                if any(a>=0 and other[a]!=x for x,a in enumerate(bridge.known)):
                    continue
                # Independent enumeration of all starting decks
                # at the left edge, retaining the bridge entry.
                for initial in permutations(range(p)):
                    a=list(initial)
                    for x in output[3-l:3]:
                        h=a.index(x)
                        if h>=k:
                            break
                        a,_=turn(a,h,d,s)
                    else:
                        if a==list(other) and len(decode(a,output[3:7+r],d,s,k))==4+r:
                            found=True
                            break
                if found:
                    break
            assert (bridge.decide(l,r,500000)["status"]=="SAT")==found


def frontier(bridge):
    calls={}
    def check(l,r):
        if (l,r) not in calls:
            assert len(calls)<90
            calls[l,r]=bridge.decide(l,r,500000)
        return calls[l,r]["status"]
    right=len(bridge.w)-bridge.end
    best=[]
    for left in range(bridge.start+1):
        while right>=0:
            status=check(left,right)
            if status=="UNKNOWN":
                return dict(status=status,best=best,
                            calls=[dict(left=l,right=r,**v) for (l,r),v in calls.items()])
            if status=="SAT":
                if best and best[-1][1]==right:
                    best.pop()
                best.append([left,right])
                break
            right-=1
        if right<0:
            break
    return dict(status="COMPLETE",best=best,
                calls=[dict(left=l,right=r,**v) for (l,r),v in calls.items()])


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    tiny()
    results={}
    paths=[source,HERE/"PLAN.md",Path(__file__)]
    for mode in ("all26","gap11","gap12"):
        path=ROOT/"experiments/naugam_physical"/(mode+".json")
        paths.append(path)
        w=json.loads(path.read_bytes())
        b=Bridge(rows["W1"],40,96,w["deck"],w["words"]["W1"],33,8,41)
        start=perf_counter()
        case=frontier(b)
        case["seconds"]=perf_counter()-start
        results[mode]=case
        print(mode,case["status"],case["best"],len(case["calls"]),
              sum(c["nodes"] for c in case["calls"]),case["seconds"],flush=True)
    payload=dict(results=results,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                         for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
