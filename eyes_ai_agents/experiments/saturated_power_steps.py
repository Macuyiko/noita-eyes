"""Fit bounded exception schedules exactly by matching initial label slots."""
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
def feasible(ct,q,a,b,pins):
    rare=[a,b]
    for j in range(2):
        i=rare[j]
        if i<0:continue
        h=(82-i-j*(q-1))%83
        c=ct[i]
        for t in range(len(ct)):
            if ct[t]!=c:continue
            k=int(a>=0 and a<t)+int(b>=0 and b<t)
            pos=(h+t+k*(q-1))%83
            if pos%2 or (pos==82)!=(t==a or t==b):return False
    phase=0
    dom=np.ones((83,83),np.bool_)
    owner=np.full(83,-1)
    slot=np.full(83,-1)
    todo=np.empty(83,np.int64)
    for t,c in enumerate(ct):
        special=(t==a or t==b)
        for h in range(83):
            pos=(h+phase)%83
            if pos%2 or ((pos==82)!=special):dom[c,h]=False
        phase=(phase+(q if special else 1))%83
        old=slot[c]
        if old>=0 and dom[c,old]:continue
        if old>=0:owner[old]=-1
        prev=np.full(83,-1)
        todo[0]=c
        start=0;end=1;free=-1
        while start<end and free<0:
            u=todo[start];start+=1
            for h in range(83):
                if dom[u,h] and prev[h]<0:
                    prev[h]=u
                    if owner[h]<0:
                        free=h
                        break
                    todo[end]=owner[h];end+=1
        if free<0:return False
        while True:
            u=prev[free];v=slot[u];owner[free]=u;slot[u]=free
            if u==c:break
            free=v
    for c in range(83):pins[c]=slot[c]
    return True

@njit
def search(ct,q):
    hits=[]
    p=np.full(83,-1)
    for a in range(-1,len(ct)):
        if feasible(ct,q,a,-1,p):hits.append((a,-1))
        if a<0:continue
        for b in range(a+1,len(ct)):
            if feasible(ct,q,a,b,p):hits.append((a,b))
    return hits

def decode(ct,q,a,b):
    slots=np.full(83,-1)
    assert feasible(ct,q,a,b,slots)
    free=iter(sorted(set(range(83))-set(slots)))
    deck=[-1]*83
    for c,h in enumerate(slots):deck[h if h>=0 else next(free)]=c
    for t,c in enumerate(ct):
        x=deck.index(c)
        assert x%2==0 and (x==82)==(t in (a,b))
        step=q if x==82 else 1
        deck=deck[-step:]+deck[:-step]

def plant():
    rng=random.Random(1711);out=[]
    for q in (2,18,42,82):
        deck=rng.sample(range(83),83);ct=[]
        for t in range(122):
            h=82 if t in (21,73) else 2*rng.randrange(41)
            ct.append(deck[h]);s=q if h==82 else 1
            deck=deck[-s:]+deck[:-s]
        ct=np.array(ct)
        hits=search(ct,q)
        assert (21,73) in hits
        decode(ct,q,21,73)
        out.append([q,len(hits)])
    return out

def parity(rows):
    seen=[set() for _ in range(83)]
    for r in rows:
        for t,c in enumerate(r):seen[c].add(t%2)
    return [c for c,s in enumerate(seen) if len(s)<2]

rows=[v[1:] for v in full.values()]
out={"parity_candidates":parity(rows),"plant":plant(),"grid":{}}
for q in range(2,83,2):
    record={}
    for n,r in zip(names,rows):
        ct=np.array(r)
        hits=search(ct,q)
        for a,b in hits:decode(ct,q,a,b)
        record[n]=[[t+1 for t in pair if t>=0] for pair in hits]
    out["grid"][q]=record
out["bound"]={q:sum(min(map(len,ss),default=3) for ss in rec.values()) for q,rec in out["grid"].items()}
out["scope"]="Raw[1,end), saturated 41+1 guarded class model. Common deck at body entry for parity collapse. Schedules searched with independent arbitrary entry decks, ordinary +1, exceptional q on full 83-cycle; all q=2,4,...,82. Zero through two exceptional reads per panel complete. No hit implies at least three. Positive schedules exactly replayed individually."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(out["parity_candidates"],out["plant"],min(out["bound"].values()),max(out["bound"].values()))
print({n:sum(len(rec[n]) for rec in out["grid"].values()) for n in names})
