"""Merge a rooted partial action, with rollback on conflicting card/head identities."""
import hashlib
import json
import random
from pathlib import Path
import numpy as np
from numba import njit

here=Path(__file__).resolve().parent
source=here/"mead_class_screen.md"
corpus=here.parent/"data/corpus.json"
text=source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
chars=sorted(set(text))
eyes=json.loads(corpus.read_bytes())["full"]["E4"][1:119]

def tracks(txt,ct,group):
    mid=len(ct)//2
    head=list(range(len(chars)))
    tags=[[i,-1] for i in head]
    root={}
    links=[]
    ties=[]
    for label in sorted(set(ct)):
        seen=[i for i,c in enumerate(ct) if c==label]
        start=min(mid,seen[0])
        end=max(mid,seen[-1])
        for i in range(start,end+1):
            v=len(tags)
            tags.append([-1,label if mid==i else -1])
            if mid==i:root[label]=v
            if i in seen:ties.append((v,head[chars.index(txt[i])]))
            if i>start:links.append((v-1,v,2*int(txt[i-1] in group)))
    edges=np.full((len(tags),4),-1)
    for a,b,k in links:edges[a,k],edges[b,k+1]=b,a
    return mid,root,np.array(tags),edges,np.array(ties)

@njit
def find(par,u):
    while par[u]!=u:u=par[u]
    return u

@njit
def merge(par,sz,tags,edges,a,b):
    pending=[(a,b)]
    count=0
    while pending:
        u,v=pending.pop()
        u,v=find(par,u),find(par,v)
        if u==v:continue
        if sz[u]<sz[v]:u,v=v,u
        for j in range(2):
            if tags[u,j]>=0 and tags[v,j]>=0 and tags[u,j]!=tags[v,j]:return -1
        par[v]=u
        sz[u]+=sz[v]
        count+=1
        for j in range(2):tags[u,j]=max(tags[u,j],tags[v,j])
        for k in range(4):
            x,y=edges[u,k],edges[v,k]
            if x>=0 and y>=0:pending.append((x,y))
            elif y>=0:edges[u,k]=y
    return count

@njit
def solve(tags,edges,ties,seed):
    np.random.seed(seed)
    n=len(tags)
    par=np.arange(n)
    sz=np.ones(n,np.int64)
    for u,v in ties:
        if merge(par,sz,tags,edges,u,v)<0:return par,edges,-1
    live=np.array([i for i in range(n) if par[i]==i])
    failures=0
    while len(live)>83 and failures<350:
        a,b=np.random.randint(len(live)),np.random.randint(len(live))
        if a==b:continue
        u,v=live[a],live[b]
        if any_conflict(tags[u],tags[v]):
            failures+=1
            continue
        pp,ss,tt,ee=par.copy(),sz.copy(),tags.copy(),edges.copy()
        z=merge(pp,ss,tt,ee,u,v)
        if z<0:
            failures+=1
            continue
        par,sz,tags,edges=pp,ss,tt,ee
        live=np.array([i for i in live if par[i]==i])
        failures=0
    return par,edges,len(live)

@njit
def any_conflict(x,y):
    return (x[0]>=0 and y[0]>=0) or (x[1]>=0 and y[1]>=0)

def make_key(txt,ct,group,mid,root,par,edges):
    live=np.flatnonzero(par==np.arange(len(par))).tolist()
    ids={v:i for i,v in enumerate(live)}
    def pos(v):return ids[find(par,v)]
    n=max(83,len(live))
    moves=[]
    for k in (0,2):
        p=[-1]*n
        for i,v in enumerate(live):
            if edges[v,k]>=0:p[i]=pos(edges[v,k])
        free=iter(sorted(set(range(n))-set(p)))
        p=[next(free) if x<0 else x for x in p]
        assert sorted(p)==list(range(n))
        moves.append(p)
    deck=[-1]*n
    for c,v in root.items():deck[pos(v)]=int(c)
    free=iter(sorted(set(range(n))-set(deck)))
    deck=[next(free) if x<0 else x for x in deck]
    for ch in reversed(txt[:mid]):
        deck=[deck[j] for j in moves[int(ch in group)]]
    heads=[pos(i) for i in range(len(chars))]
    assert len(set(heads))==len(chars) and sorted(deck)==list(range(n))
    key=dict(deck=deck.copy(),rows=moves,heads=heads)
    for ch,c in zip(txt,ct):
        assert deck[heads[chars.index(ch)]]==c
        nxt=deck.copy()
        for i,j in enumerate(moves[int(ch in group)]):nxt[j]=deck[i]
        deck=nxt
    return key

def run(txt,ct,group):
    mid,root,tags,edges,ties=tracks(txt,ct,group)
    best=None
    sizes=[]
    for seed in range(4):
        par,e,n=solve(tags.copy(),edges.copy(),ties,seed)
        if n<0:return dict(contradiction=True)
        key=make_key(txt,ct,group,mid,root,par,e)
        sizes.append(len(key["deck"]))
        if best is None or sizes[-1]<len(best["deck"]):best=key
    return dict(sizes=sizes,key=best)

rng=random.Random(1703)
deck=list(range(83))
rng.shuffle(deck)
rows=[rng.sample(range(83),83) for _ in range(2)]
plant=[]
for ch in text:
    plant.append(deck[chars.index(ch)])
    order=sorted(range(83),key=rows[int(ch in "an")].__getitem__)
    deck=[deck[i] for i in order]
out={}
for name,txt,ct,group in (("plant",text,plant,"an"),("an",text,eyes,"an"),("en",text,eyes,"en"),("rotate_an",text[17:]+text[:17],eyes,"an"),("rotate_en",text[17:]+text[:17],eyes,"en")):
    out[name]={n:run(txt[:n],ct[:n],group) for n in (35,54,88,118)}
    print(name,[min(r.get("sizes",[0])) for r in out[name].values()],flush=True)
    alternatives={}
    for label in range(83):
        test=run(txt[:36],ct[:35]+[label],group)
        if test.get("contradiction"):
            alternatives[label]="impossible"
        elif min(test["sizes"])==83:
            alternatives[label]=test["key"]
        else:
            alternatives[label]="unknown"
    out[name]["cell36"]=alternatives
    print("cell36",sum(isinstance(v,dict) for v in alternatives.values()),
          sum(v=="unknown" for v in alternatives.values()),flush=True)
out["scope"]="E4 raw[1,1+n), heads sorted distinct source characters, mid=n//2, two arbitrary old-to-new position permutations. Four fixed search seeds, 350 consecutive failed proposals; greedy upper bounds only. Exposed prefixes; no held-out key selection."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,source,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
