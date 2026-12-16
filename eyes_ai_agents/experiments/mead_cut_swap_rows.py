"""Closed card paths for two cuts with a fixed transposition on the second row."""
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
here = Path(__file__).resolve().parent
src = here/"mead_class_screen.md"
corpus = here.parent/"data/corpus.json"
text = src.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
abc = sorted(set(text))
row = json.loads(corpus.read_bytes())["full"]["E4"][1:119]

def classes(seed):
    return [int(hashlib.sha256(f"eyes-class-{seed}{c}".encode()).digest()[0]<128) for c in abc]

@njit
def admits(pt,ct,group,b,d):
    # Forward chart maps each current head position to its initial slot.
    n=len(pt)
    charts=np.empty((n,83),np.int64)
    inverse=np.empty_like(charts)
    slots=np.arange(83)
    for t in range(n):
        for j in range(83):
            charts[t,j]=slots[j]
            inverse[t,slots[j]]=j
        if group[pt[t]]==1:
            slots=np.roll(slots,-1)
        else:
            slots=np.roll(slots,-b)
            slots[0],slots[d]=slots[d],slots[0]
    # Bipartite graph: letter head <-> ciphertext label's initial slot.
    # An assigned value at a root uniquely propagates through its component.
    seen=np.zeros(110,np.bool_)
    for start in range(27):
        if seen[start]:continue
        queue=np.empty(110,np.int64)
        queue[0]=start
        good=False
        for root in range(83):
            val=np.full(110,-1)
            owner=np.full((2,83),-1)
            val[start]=root
            owner[0,root]=start
            count=1
            q=0
            ok=True
            while q<count and ok:
                node=queue[q]
                seen[node]=True
                q+=1
                for t in range(n):
                    if ct[t]<0:continue
                    if node==pt[t]:
                        dest=27+ct[t]
                        v=charts[t,val[node]]
                    elif node==27+ct[t]:
                        dest=pt[t]
                        v=inverse[t,val[node]]
                    else:continue
                    if val[dest]>=0:
                        if val[dest]!=v:ok=False;break
                    else:
                        side=int(dest>=27)
                        if owner[side,v]>=0:ok=False;break
                        owner[side,v]=dest
                        val[dest]=v
                        queue[count]=dest
                        count+=1
            if ok:good=True;break
        if not good:return False
    return True

@njit
def grid(pt,ct,g):
    first=np.zeros((83,41),np.bool_)
    whole=first.copy()
    for b in range(83):
        for d in range(1,42):
            if admits(pt[:88],ct[:88],g,b,d):
                first[b,d-1]=True
                whole[b,d-1]=admits(pt,ct,g,b,d)
    return first,whole

def encrypt():
    g=classes(129)
    deck=list(range(83));ct=[]
    for ch in text:
        a=abc.index(ch);ct.append(deck[a])
        step=2 if g[a] else 5
        deck=deck[step:]+deck[:step]
        if not g[a]:deck[2],deck[20]=deck[20],deck[2]
    return ct

def run(txt,ct):
    p=np.array([abc.index(c) for c in txt]);c=np.array(ct)
    records=[]
    for seed in [*range(16),129]:
        base=np.array(classes(seed))
        for flip in range(2):
            a,z=grid(p,c,base^flip)
            records.append(dict(seed=seed,flip=flip,first=int(a.sum()),full=[[int(i),int(j)+1] for i,j in zip(*np.where(z))]))
    return records

out={}
for name,txt,ct in [('plant',text,encrypt()),('target',text,row),('rotated',text[17:]+text[:17],row)]:
    rec=run(txt,ct)
    if name=='plant':
        assert [44,9] in next(r['full'] for r in rec if r['seed']==129 and r['flip']==0)
    out[name]=rec
    print(name,sum(r['first'] for r in rec),sum(len(r['full']) for r in rec),flush=True)
# Predict each suffix output using the fitted parameters, 88 observed labels,
# the proposed input up to that point, and no other suffix outputs.
p=np.array([abc.index(ch) for ch in text])
actual=encrypt()
params=[(r["seed"],r["flip"],b,d) for r in out["plant"] if r["first"] for b,d in r["full"]]
assert sum(r["first"] for r in out["plant"])==1 and len(params)==1
seed,flip,b,d=params[0]
group=np.array(classes(seed))^flip
domains=[]
for t in range(88,118):
    masked=np.array(actual[:88]+[-1]*(t-87))
    possible=[]
    for label in range(83):
        masked[-1]=label
        if admits(p[:t+1],masked,group,b,d):
            possible.append(label)
    assert actual[t] in possible
    domains.append(possible)
out["plant_suffix_domains"]=domains
print("blind plant domain sizes", [len(x) for x in domains])
out['scope']='E4 raw[1,89) fit, [89,119) extension. Exposed exact source. Normalize nonzero ordinary left cut to 1 by scaling coordinates; translate swap to (0,d), d<=41 by choosing endpoint. Independent component relaxation, only rejections conclusive. Plant fully specified in script.'
out['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,corpus,Path(__file__))}
Path(__file__).with_suffix('.json').write_text(json.dumps(out))
