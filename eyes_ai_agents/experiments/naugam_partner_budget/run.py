"""A dual capacity bound for shared-reset swap-and-rotate card trajectories."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P=83
INF=1000000


@njit
def costs(rows,lengths,d,s,k,price):
    cost=np.zeros((P,P),np.int64)
    action=np.zeros((len(rows),P,rows.shape[1],P),np.uint8)
    last=np.full((len(rows),P),-1,np.int64)
    for n in range(len(rows)):
        for t in range(lengths[n]):
            last[n,rows[n,t]]=t
    for n in range(len(rows)):
        for x in range(P):
            if last[n,x]<0:
                continue
            nxt=np.zeros(P,np.int64)
            cur=nxt.copy()
            for t in range(last[n,x],-1,-1):
                shift=(t*s)%P
                read=rows[n,t]==x
                for pos in range(P):
                    h=(pos+shift)%P
                    partner=(pos-d)%P
                    partner_read=(partner+shift)%P
                    if read:
                        cur[pos]=nxt[(pos+d)%P] if h<k else INF
                    else:
                        idle=k>(h<k)+(partner_read<k and d!=0)
                        stay=nxt[pos] if idle else INF
                        change=nxt[partner]+price[n,t] if d and partner_read<k else INF
                        if change<stay:
                            cur[pos]=change
                            action[n,x,t,pos]=1
                        else:
                            cur[pos]=stay
                cur,nxt=nxt,cur
            for j in range(P):
                cost[x,j]=min(INF,cost[x,j]+nxt[j])
    return cost,action,last


@njit
def assignment(a):
    n=len(a)
    u=np.zeros(n+1,np.int64)
    v=u.copy()
    p=u.copy()
    parent=u.copy()
    for i in range(1,n+1):
        p[0]=i
        j0=0
        slack=np.full(n+1,INF*2,np.int64)
        used=np.zeros(n+1,np.bool_)
        while True:
            used[j0]=True
            i0=p[j0]
            delta=INF*2
            j1=0
            for j in range(1,n+1):
                if not used[j]:
                    cur=a[i0-1,j-1]-u[i0]-v[j]
                    if cur<slack[j]:
                        slack[j]=cur
                        parent[j]=j0
                    if slack[j]<delta:
                        delta=slack[j]
                        j1=j
            for j in range(n+1):
                if used[j]:
                    u[p[j]]+=delta
                    v[j]-=delta
                else:
                    slack[j]-=delta
            j0=j1
            if p[j0]==0:
                break
        while j0:
            j1=parent[j0]
            p[j0]=p[j1]
            j0=j1
    col=np.empty(n,np.int64)
    for j in range(1,n+1):
        col[p[j]-1]=j-1
    return col,u[1:],v[1:]


@njit
def demand(rows,action,last,key,d):
    out=np.zeros_like(rows)
    for n in range(len(rows)):
        for x in range(P):
            pos=key[x]
            for t in range(last[n,x]+1):
                if rows[n,t]==x:
                    pos=(pos+d)%P
                elif action[n,x,t,pos]:
                    out[n,t]+=1
                    pos=(pos-d)%P
    return out


def packed(rows):
    lengths=np.array(list(map(len,rows.values())),np.int64)
    a=np.full((len(rows),max(lengths)),-1,np.int64)
    for n,seq in enumerate(rows.values()):
        a[n,:len(seq)]=seq
    return a,lengths


def plant(rows,d,s,k,seed):
    rng=Random(seed)
    reset=rng.sample(range(P),P)
    initial=np.argsort(reset)
    result={}
    for n,seq in rows.items():
        deck=reset.copy()
        values=[]
        for _ in seq:
            h=rng.randrange(k)
            values.append(deck[h])
            q=(h+d)%P
            deck[h],deck[q]=deck[q],deck[h]
            if s:
                deck=deck[-s:]+deck[:-s]
        result[n]=values
    return result,initial


def score(rows,d,s,k,truth=None):
    a,lengths=packed(rows)
    active=a>=0
    weight=active.astype(np.int64)
    rounds=[]
    for i in range(12):
        matrix,action,last=costs(a,lengths,d,s,k,weight)
        key,u,v=assignment(matrix)
        lower=int(matrix[np.arange(P),key].sum())
        total=int(weight.sum())
        assert np.all(u[:,None]+v[None,:]<=matrix)
        assert lower==int(u.sum()+v.sum())
        if truth is not None:
            assert matrix[np.arange(P),truth].sum()<=total
        entry=dict(lower=lower,total=total,margin=lower-total)
        if lower>total:
            entry.update(weight=weight.tolist(),u=u.tolist(),v=v.tolist())
            rounds.append(entry)
            break
        counts=demand(a,action,last,key,d)
        assert int((counts*weight).sum())==lower
        entry["overbooked"]=int(np.sum(counts>1))
        rounds.append(entry)
        weight=np.maximum(0,weight+np.sign(counts-1))*active
    return rounds


def main():
    source=ROOT/"data/corpus.json"
    prior=ROOT/"experiments/naugam_offsets/reset_result.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    previous=json.loads(prior.read_bytes())["results"]
    result={}
    for start in (0,1):
        data={n:a[start:] for n,a in rows.items()}
        seeds={(r["d"],r["s"],r["k"]) for r in previous[f"raw{start}_gap0"]
               if r["status"]=="open" and r["k"]<=22 and r["d"]}
        seeds.add((33,8,41))
        reports=[]
        for index,(d,s,k) in enumerate(sorted(seeds)):
            synthetic,truth=plant(data,d,s,k,504000+index)
            control=score(synthetic,d,s,k,truth)
            target=score(data,d,s,k)
            record=dict(d=d,s=s,k=k,actual=target,plant=control)
            reports.append(record)
            if (d,s)==(33,8) or target[-1]["margin"]>0:
                print(start,d,s,k,"target",[(r["lower"],r["total"]) for r in target],
                      "plant max margin",max(r["margin"] for r in control),flush=True)
        result[start]=reports
        print(start,"cases",len(reports),"excluded",
              sum(r["actual"][-1]["margin"]>0 for r in reports),flush=True)
    paths=(source,prior,HERE/"PLAN.md",Path(__file__))
    data=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"result.json").write_text(json.dumps(data,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
