"""Exact segment matching for 41 ordinary heads, one exceptional head and 41 reserves."""
import hashlib
import json
import random
from pathlib import Path
import numpy as np
from numba import njit

corpus=Path(__file__).resolve().parent.parent/"data/corpus.json"
full=json.loads(corpus.read_bytes())["full"]

def layout(m):
    odd=2*m+1
    step=list(range(83))
    for i in range(odd):step[i]=(i+1)%odd
    for i in range(odd,83,2):step[i],step[i+1]=i+1,i
    heads=list(range(0,2*m,2))+list(range(odd,83,2))
    reserve={step[h] for h in heads}
    assert len(heads)==41 and reserve.isdisjoint([*heads,2*m]) and len(reserve)==41
    pairs=[(h,step[step[step[h]]]) for h in heads if step[step[step[h]]] in heads]
    assert pairs==([(2*m-2,0)] if m else [])
    return step,heads,2*m

@njit
def assign(domain,slot,owner,c):
    # Called after deleting options for one label; rematch only that label.
    old=slot[c]
    if old>=0 and domain[c,old]:return True
    if old>=0:owner[old]=-1
    todo=np.empty(83,np.int64);todo[0]=c
    prev=np.full(83,-1)
    k=0;n=1
    while k<n:
        u=todo[k];k+=1
        for h in range(83):
            if not domain[u,h] or prev[h]>=0:continue
            prev[h]=u
            v=owner[h]
            if v<0:
                while True:
                    u=prev[h];v=slot[u];owner[h]=u;slot[u]=h
                    if u==c:return True
                    h=v
            todo[n]=v;n+=1
    return False

@njit
def cover(ct,eligible,special):
    # Each break is a genuine read of the exceptional head followed by a
    # freely reset deck. Before the first read the entry deck is also free.
    n=len(ct);dp=np.full(n+1,n+1);dp[0]=0
    previous=np.full(n+1,-1)
    for start in range(n):
        if dp[start]>n:continue
        domain=np.ones((83,83),np.bool_)
        slot=np.full(83,-1);owner=np.full(83,-1)
        for t in range(start,n):
            c=ct[t];age=t-start;h=special[age]
            if dp[start]+1<dp[t+1] and domain[c,h]:
                saved=domain[c].copy()
                domain[c]=False;domain[c,h]=True
                if assign(domain,slot.copy(),owner.copy(),c):
                    dp[t+1]=dp[start]+1;previous[t+1]=start
                domain[c]=saved
            domain[c]&=eligible[age]
            if not assign(domain,slot,owner,c):break
            if t==n-1 and dp[start]<dp[n]:
                dp[n]=dp[start];previous[n]=-start-2
    return dp[n],previous

@njit
def first_costs(ct,eligible,special):
    n=len(ct);suffix=np.zeros(n+1,np.int64);first=np.full(n+1,10000)
    for start in range(n-1,-1,-1):
        best=10000
        domain=np.ones((83,83),np.bool_)
        slot=np.full(83,-1);owner=np.full(83,-1)
        for t in range(start,n):
            c=ct[t];age=t-start;h=special[age]
            if domain[c,h]:
                saved=domain[c].copy();domain[c]=False;domain[c,h]=True
                if assign(domain,slot.copy(),owner.copy(),c):
                    val=1+suffix[t+1]
                    best=min(best,val)
                    if start==0:first[t]=val
                domain[c]=saved
            domain[c]&=eligible[age]
            if not assign(domain,slot,owner,c):break
            if t==n-1:
                best=0
                if start==0:first[n]=0
        suffix[start]=best
    return first

def opening_bound(rows,ok,spec,first):
    # Each candidate freezes the common deck through the first exceptional
    # column. Individual first-cut costs continue to use full later bodies.
    domains={}
    best=10000;winners=[]
    def matching(dom):
        owners={}
        def place(c,seen):
            for h in dom[c]-seen:
                seen.add(h)
                if h not in owners or place(owners[h],seen):
                    owners[h]=c
                    return True
            return False
        return all(place(c,set()) for c in sorted(dom,key=lambda x:len(dom[x])))
    for t in range(min(map(len,rows))):
        heads=set(np.flatnonzero(ok[t]))
        vals={r[t] for r in rows}
        def append(v):
            d=domains.copy()
            for c in vals:
                allowed={int(spec[t])} if c==v else heads
                d[c]=d.get(c,allowed)&allowed
            return d
        for v in vals:
            cost=sum(int(f[t] if r[t]==v else min(f[t+1:])) for r,f in zip(rows,first))
            if cost<=best and matching(append(v)):
                if cost<best:winners=[]
                best=cost;winners.append([t+1,v])
        domains=append(-1)
        if not matching(domains):break
    else:
        # A first exception beyond the tested common length cannot be excluded here.
        best=min(best,sum(min(f[t+1:]) for f in first))
    return int(best),winners

def tables(step,heads,rare,length):
    p=np.arange(83)
    ok=[];spec=[]
    for _ in range(length):
        ok.append(np.isin(p,heads));spec.append(int(np.flatnonzero(p==rare)[0]))
        p=np.array(step)[p]
    return np.array(ok),np.array(spec)

def scan(rows):
    result=[]
    for m in range(42):
        step,heads,rare=layout(m)
        ok,spec=tables(step,heads,rare,max(map(len,rows)))
        costs=[];cuts=[]
        for r in rows:
            cost,back=cover(np.array(r),ok,spec)
            t=len(r);events=[]
            while t>0:
                start=int(back[t])
                if start<0:t=-start-2
                else:events.append(t);t=start
            assert len(events)==cost
            costs.append(int(cost));cuts.append(sorted(events))
        first=[first_costs(np.array(r),ok,spec) for r in rows]
        assert [min(f) for f in first]==costs
        bound,winners=opening_bound(rows,ok,spec,first)
        result.append(dict(m=m,cost=sum(costs),by_panel=costs,events=cuts,opening_bound=bound,opening_opt=winners))
    return result

rows=[v[1:] for v in full.values()]
rng=random.Random(1710)
controls=[]
for m in (0,1,19,41):
    step,heads,rare=layout(m)
    # Randomly reconnect even alternating components while preserving read parity.
    even_res=[step[h] for h in heads if h>2*m]
    other=[h for h in heads if h>2*m];rng.shuffle(other)
    for i,h in zip(even_res,other):step[i]=h
    exc=rng.sample(range(83),83)
    j=exc.index(step[heads[0]])
    exc[j],exc[rare]=exc[rare],exc[j]
    actual=0;plant=[]
    common=rng.sample(range(83),83)
    for template in rows:
        deck=common.copy() if m in (19,41) else rng.sample(range(83),83)
        ct=[]
        for _ in template:
            h=rare if rng.random()<0.04 else rng.choice(heads)
            ct.append(deck[h]);move=exc if h==rare else step
            actual+=h==rare
            new=deck.copy()
            for i,j in enumerate(move):new[j]=deck[i]
            deck=new
        plant.append(ct)
    ok,spec=tables(*layout(m),max(map(len,plant)))
    lower=sum(int(cover(np.array(r),ok,spec)[0]) for r in plant)
    assert lower<=actual
    common_bound=None
    if m in (19,41):
        first=[first_costs(np.array(r),ok,spec) for r in plant]
        common_bound=opening_bound(plant,ok,spec,first)[0]
        assert common_bound<=actual
    controls.append([m,actual,lower,common_bound])
result=scan(rows)
out=dict(shapes=result,plant=controls,scope="All nine bodies raw[1,end), private entries, universal no doubles for 41 ordinary fixed heads and one special. Ordinary permutation fixed, rare emission pinned to special head, deck reset arbitrary after it. Exact minimum in reset relaxation; minimizing schedules can use different exceptional maps at each break.")
out["opening_scope"]="Common entry constraints enforced through first exceptional column, with independent panel first-event costs thereafter. Necessary for common-root full keys."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print("costs",[r["cost"] for r in result],"plants",controls)
print("common first column",min(r["opening_bound"] for r in result))
