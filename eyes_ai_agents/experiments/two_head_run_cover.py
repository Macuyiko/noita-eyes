"""Exact ordinary-run test for two readable heads on arbitrary 83-slot permutation cycles."""
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from numba import njit

corpus=Path(__file__).resolve().parent.parent/"data/corpus.json"
full=json.loads(corpus.read_bytes())["full"]
names=list(full)
@njit
def longest(ct,start,one,two,shared):
    a=np.full(83,-1)
    b=np.full(83,-1)
    slot=np.full(83,-1)
    occupant=np.full(83,-1)
    queue=np.zeros(83,np.int64)
    for t in range(start,len(ct)):
        c=ct[t];age=t-start
        x=(-age)%one
        y=(two-age)%one if shared else one+(-age)%two
        if a[c]<0:
            a[c],b[c]=x,y
        else:
            u,v=a[c],b[c]
            if u!=x and u!=y:u=-1
            if v!=x and v!=y:v=-1
            if u<0:u,v=v,-1
            if u<0:return t
            a[c],b[c]=u,v
        old=slot[c]
        if old>=0 and (old==a[c] or old==b[c]):continue
        if old>=0:occupant[old]=-1
        prev=np.full(83,-1)
        seen=np.zeros(83,np.bool_)
        seen[c]=True
        queue[0]=c
        count=1;idx=0;free=-1
        while idx<count and free<0:
            u=queue[idx];idx+=1
            for h in (a[u],b[u]):
                if h<0 or prev[h]>=0:continue
                prev[h]=u
                v=occupant[h]
                if v<0:
                    free=h
                    break
                if not seen[v]:
                    seen[v]=True;queue[count]=v;count+=1
        if free<0:return t
        while True:
            u=prev[free];v=slot[u]
            slot[u]=free;occupant[free]=u
            if u==c:break
            free=v
    return len(ct)

@njit
def cover(ct,l,d,s):
    start=0
    skipped=[]
    while start<len(ct):
        end=longest(ct,start,l,d,s)
        if end<len(ct):skipped.append(end+1)
        start=end+1
    return skipped

def scan(rows):
    rows=[np.array(r) for r in rows]
    best=sum(map(len,rows))+1
    opts=[]
    for shared in (False,True):
        for l in range(2,84):
            ds=range(2,l//2+1) if shared else range(l,84-l)
            for d in ds:
                cuts=[cover(ct,l,d,shared) for ct in rows]
                score=sum(map(len,cuts))
                if score<best:opts=[];best=score
                if score==best:opts.append(dict(shared=shared,l=l,d=d,cuts=cuts))
    return dict(cost=best,optimal=opts)

def controls():
    rng=random.Random(1709)
    for _ in range(100):
        l,d,s=rng.choice([(7,2,True),(4,5,False)])
        ct=np.array(rng.choices(range(8),k=10))
        def direct(i,j,used):
            if i>=j:return True
            c=ct[i];x=(-i)%l;y=(d-i)%l if s else l+(-i)%d
            if c in used:return used[c] in (x,y) and direct(i+1,j,used)
            return any(direct(i+1,j,{**used,c:h}) for h in (x,y) if h not in used.values())
        dp=[0]
        for j in range(1,len(ct)+1):
            dp.append(min([dp[j-1]+1]+[0 if i==0 else dp[i-1]+1 for i in range(j) if direct(i,j,{})]))
        assert dp[-1]==len(cover(ct,l,d,s))
    deck=list(range(83));rows=[];true=0
    for n in names:
        deck=list(range(83));out=[]
        for _ in full[n][1:]:
            h=rng.choices([0,5,23],weights=[8,8,1])[0]
            out.append(deck[h])
            if h==23:
                true+=1;deck=deck[-7:]+deck[:-7]
            else:deck=deck[-1:]+deck[:-1]
        rows.append(out)
    result=scan(rows)
    assert result["cost"]<=true
    return dict(true=true,relaxed=result["cost"])

out={"plant":controls(),"target":scan([v[1:] for v in full.values()])}
out["scope"]="Nine raw[1,end) bodies; 83 slots, exactly two ordinary fixed heads under one permutation, universal no doubles. Shared orbit shape; completely free deck assignment per ordinary segment, each removed cell can reset. Greedy longest valid prefix is optimal since admissibility is hereditary on intervals. Raw skipped cells give one relaxed optimum. No inter-run compatibility claimed."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(out["plant"],out["target"]["cost"],len(out["target"]["optimal"]))
