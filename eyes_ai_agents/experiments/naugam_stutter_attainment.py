"""Find and replay a full-input-window deck attaining the stutter lower bound."""
import hashlib,json
from pathlib import Path
import numpy as np
from numba import njit
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
@njit
def trace(root,ct):
    ds=root.copy()
    pos=np.argsort(ds)
    out=np.zeros(len(ct),np.int64)
    for j,c in enumerate(ct):
        i=pos[c];k=(i+1)%83;v=ds[k]
        out[j]=i
        ds[k]=c;ds[i]=v;pos[c]=k;pos[v]=i
    return out
@njit
def opt(x,y):
    best=999
    for seed in range(120):
        np.random.seed(144600+seed)
        order=np.random.permutation(83)
        cost=999
        for it in range(20000):
            i=np.random.randint(83);j=np.random.randint(83)
            order[i],order[j]=order[j],order[i]
            a=trace(order,x);b=trace(order,y)
            val=6*np.sum(a[1:25]!=b[1:25])+np.sum(a[25:]!=b[25:])
            if val<best:
                best=val;record=order.copy()
                if best==6:return best,record
            temp=.13 if it%1000<800 else .55
            if val<=cost or np.random.random()<np.exp((cost-val)/temp):cost=val
            else:order[i],order[j]=order[j],order[i]
    return best,record
a=np.array(rows['E1'][:50]);b=np.array(rows['W1'][:50])
score,root=opt(a,b)
heads=[];root=root.tolist()
for row in (a,b):
    deck=root.copy();w=[]
    for c in row:
        i=deck.index(c);j=(i+1)%83
        w.append(i);deck[i],deck[j]=deck[j],deck[i]
    heads.append(w)
diff=[j for j,(u,v) in enumerate(zip(*heads)) if u!=v]
print(score,diff,flush=True)
# In normalized cyclic coordinates the same path realizes physical D and S
# at input heads (D*i+S*t+offset)%83. Minimize the enclosing read window.
best=(84,None)
for d in range(1,83):
    for s in range(83):
        positions=sorted({(d*i+s*t)%83 for w in heads for t,i in enumerate(w)})
        gap,after=max(((y-x)%83,y) for x,y in zip(positions,positions[1:]+positions[:1]))
        width=84-gap
        if width<best[0]:best=(width,(d,s,(-after)%83))
width,(d,s,off)=best
key=[0]*83
for i,c in enumerate(root):key[(d*i+off)%83]=c
physical=[]
for n,row in zip(('E1','W1'),(a,b)):
    deck=key.copy();w=[]
    for c in row:
        i=deck.index(c);assert i<width
        w.append(i);j=(i+d)%83;deck[i],deck[j]=deck[j],deck[i]
        if s:deck=deck[-s:]+deck[:-s]
    physical.append(w)
assert diff==[j for j,(u,v) in enumerate(zip(*physical)) if u!=v]
print(width,d,s)
(here/'naugam_stutter_attainment.json').write_text(json.dumps(dict(diff=diff,root=key,heads=physical,K=width,D=d,S=s,
    coords='full raw0 E1/W1 prefixes [0:50), common root, [1:25) tied; widths heuristic upper bound',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
