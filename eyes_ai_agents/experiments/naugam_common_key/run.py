"""Search for one physical Naugam deck across all panels."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
P,D,S,K=83,33,8,41


def trie(rows):
    children=[{}]
    ends=[]
    for seq in rows.values():
        v=0
        for eye in seq:
            if eye not in children[v]:
                children[v][eye]=len(children)
                children.append({})
            v=children[v][eye]
        ends.append(v)
    traversal=[]
    def walk(v,t):
        for x,w in children[v].items():
            traversal.append((w,x,t))
            walk(w,t+1)
            traversal.append((-w,x,t))
    walk(0,0)
    return children,ends,np.array(traversal,np.int64)


def literal(deck,seq):
    a=deck.copy()
    word=[]
    for x in seq:
        h=a.index(x)
        word.append(h)
        j=(h+D)%P
        a[h],a[j]=a[j],a[h]
        a=a[-S:]+a[:-S]
    return word


def plant(rows,seed):
    rng=Random(seed)
    initial=rng.sample(range(P),P)
    children,ends,_=trie(rows)
    paths={}
    def walk(v,deck,seq):
        paths[v]=seq
        for (x,w),h in zip(children[v].items(),rng.sample(range(K),len(children[v])),strict=True):
            a=deck.copy()
            j=(h+D)%P
            a[h],a[j]=a[j],a[h]
            walk(w,a[-S:]+a[:-S],seq+[deck[h]])
    walk(0,initial,[])
    data=dict(zip(rows,(paths[v] for v in ends),strict=True))
    assert trie(rows)[2].shape==trie(data)[2].shape
    return data,initial


@njit
def evaluate(key,events,state,origins,reads,bad,partners):
    for i in range(P):
        x=key[i]
        state[i]=x
        origins[x]=i
    count=0
    distance=0
    for node,x,t in events:
        if node>0:
            a=origins[x]
            reads[node]=a
            head=(a+t*S)%P
            if head>=K:
                count+=1
                distance+=min(head-K+1,P-head)
                goal=K-1 if head-K+1<=P-head else 0
                bad[count-1]=x
                partners[count-1]=state[(goal-t*S)%P]
        else:
            a=reads[-node]
        b=(a+D)%P
        x,y=state[a],state[b]
        state[a],state[b]=y,x
        origins[x],origins[y]=b,a
    return count,distance


@njit
def anneal(key,events,budget,seed):
    np.random.seed(seed)
    state=np.empty(P,np.int64)
    origins=state.copy()
    reads=np.empty(len(events)//2+1,np.int64)
    bad=np.empty(len(reads),np.int64)
    partners=bad.copy()
    inverse=np.argsort(key)
    illegal,dist=evaluate(key,events,state,origins,reads,bad,partners)
    value=4*illegal+0.08*dist
    score=value
    best=key.copy()
    cached=True
    for i in range(budget):
        if score==0:
            break
        if not cached:
            illegal,dist=evaluate(key,events,state,origins,reads,bad,partners)
        if illegal and np.random.random()<0.7:
            index=np.random.randint(illegal)
            x=bad[index]
            y=partners[index] if np.random.random()<0.65 else np.random.randint(P)
        else:
            x,y=np.random.randint(P),np.random.randint(P)
        a,b=inverse[x],inverse[y]
        key[a],key[b]=y,x
        inverse[x],inverse[y]=b,a
        illegal,dist=evaluate(key,events,state,origins,reads,bad,partners)
        v=4*illegal+0.08*dist
        temp=9.0*(0.35/9.0)**(i/max(1,budget-1))
        cached=v<=value or np.random.random()<np.exp((value-v)/temp)
        if cached:
            value=v
            if v<score:
                score=v
                best=key.copy()
        else:
            key[a],key[b]=x,y
            inverse[x],inverse[y]=a,b
    illegal,dist=evaluate(best,events,state,origins,reads,bad,partners)
    return best,illegal,dist


def report(key,rows,limits,events):
    key=key.tolist()
    state=np.empty(P,np.int64)
    reads=np.empty(len(events)//2+1,np.int64)
    bad=reads.copy()
    illegal,dist=evaluate(np.array(key),events,state,state.copy(),reads,bad,bad.copy())
    words={n:literal(key,a) for n,a in rows.items()}
    status={}
    for n,w in words.items():
        first=next((t for t,h in enumerate(w) if h>=K),len(w))
        status[n]=dict(first=first,training_illegal=sum(h>=K for h in w[:limits[n]]),
                       reserve_illegal=sum(h>=K for h in w[limits[n]:]))
    return dict(key=key,illegal=int(illegal),distance=int(dist),status=status)


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    out={}
    for start in (0,1):
        actual={n:a[start:] for n,a in rows.items()}
        synthetic,true_key=plant(actual,50383+start)
        limits={n:2*len(a)//3-start for n,a in rows.items()}
        for name,data in (("plant",synthetic),("actual",actual)):
            trials=[]
            stages=[{n:a[:min(limit,limits[n])] for n,a in data.items()}
                    for limit in (16,32,48,10000)]
            events=[trie(case)[2] for case in stages]
            if name=="plant":
                truth=report(np.array(true_key),data,limits,events[-1])
                assert truth["illegal"]==0 and all(r["first"]==len(data[n])
                                                   for n,r in truth["status"].items())
            start_time=perf_counter()
            for i in range(4):
                key=np.array(Random(503900+i).sample(range(P),P))
                progress=[]
                for j,e in enumerate(events):
                    key,illegal,dist=anneal(key,e,80000,5039000+4*i+j)
                    progress.append([int(illegal),int(dist),len(e)//2])
                record=report(key,data,limits,events[-1])
                record["stages"]=progress
                trials.append(record)
                print(start,name,i,progress,flush=True)
            selected=min(range(len(trials)),key=lambda i:4*trials[i]["illegal"]+0.08*trials[i]["distance"])
            case=dict(trials=trials,selected=selected,limits=limits,seconds=perf_counter()-start_time)
            if name=="plant":
                case.update(data=synthetic,truth=true_key)
            out[f"raw{start}_{name}"]=case
    paths=(source,HERE/"PLAN.md",Path(__file__))
    payload=dict(cases=out,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
