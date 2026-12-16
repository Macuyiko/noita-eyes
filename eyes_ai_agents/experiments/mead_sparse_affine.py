"""Screen two affine rows up to a shared affine change of slot coordinates."""
import hashlib
import json
import random
from pathlib import Path
import numpy as np
from numba import njit

here = Path(__file__).resolve().parent
source = here / "mead_class_screen.md"
corpus = here.parent / "data/corpus.json"
screen = here / "mead_sparse_classes.json"
text = source.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
chars = sorted(set(text))
ct = json.loads(corpus.read_bytes())["full"]["E4"][1:119]

def representatives():
    for a in range(1,83):
        for b in range(1,83):
            if a != 1:
                # Put the first fixed point at zero, then scale the second offset.
                yield a,0,b,0
                yield a,0,b,1
            elif b != 1:
                yield a,0,b,0
                yield a,1,b,0
            else:
                yield 1,0,1,0
                yield 1,0,1,1
                for d in range(83):
                    yield 1,1,1,d

keys = np.array(list(representatives()))
inverse = np.array([0]+[pow(i,-1,83) for i in range(1,83)])

@njit
def passes(key, inputs, groups, outputs, inv):
    # Each head and each label's entry position equals m*X+k for its
    # component's root X. Enumerate the 83 root values inside each component.
    n = len(inputs)
    slopes = np.empty(n,np.int64)
    offsets = np.empty(n,np.int64)
    m,k = 1,0
    for i in range(n):
        slopes[i],offsets[i] = m,k
        a,d = key[2*groups[i]],key[2*groups[i]+1]
        m,k = a*m%83,(a*k+d)%83
    seen = np.zeros(110,np.bool_)
    for initial in range(27):
        if seen[initial]:continue
        success = False
        for root in range(83):
            values = np.full(110,-1)
            owners = np.full((2,83),-1)
            values[initial]=root
            owners[0,root]=initial
            stack=[initial]
            ok=True
            while stack and ok:
                u=stack.pop()
                seen[u]=True
                for t in range(n):
                    if u==inputs[t]:
                        v=27+outputs[t]
                        x=(values[u]-offsets[t])*inv[slopes[t]]%83
                    elif u==27+outputs[t]:
                        v=inputs[t]
                        x=(slopes[t]*values[u]+offsets[t])%83
                    else:continue
                    if values[v]>=0:
                        if values[v]!=x:ok=False;break
                    else:
                        side=int(v>=27)
                        if owners[side,x]>=0:ok=False;break
                        owners[side,x]=v
                        values[v]=x
                        stack.append(v)
            if ok:success=True;break
        if not success:return False
    return True

@njit
def scan(keys, p, g, c, inv):
    first=[]
    full=[]
    for i,key in enumerate(keys):
        if passes(key,p[:88],g[:88],c[:88],inv):
            first.append(i)
            if passes(key,p,g,c,inv):full.append(i)
    return first,full

def evaluate(txt, outputs, names):
    p=np.array([chars.index(c) for c in txt])
    out={}
    for name in names:
        g=np.array([int(c in name) for c in txt])
        first,full=scan(keys,p,g,np.array(outputs),inverse)
        out[name]=dict(prefix=keys[first,:].tolist(),whole=keys[full,:].tolist())
    return out

rng=random.Random(1702)
slots=list(range(83))
rng.shuffle(slots)
heads=rng.sample(range(83),len(chars))
plant=[]
for c in text:
    plant.append(slots[heads[chars.index(c)]])
    a,d=(11,1) if c in "an" else (7,0)
    moved=[0]*83
    for i,label in enumerate(slots):moved[(a*i+d)%83]=label
    slots=moved
controls=json.loads(screen.read_bytes())["offsets"]
out={"plant":evaluate(text,plant,["an","en"])}
assert [7,0,11,1] in out["plant"]["an"]["whole"]
for off in (0,17):
    out[str(off)]=evaluate(text[off:]+text[:off],ct,sum(controls[off],[]))

@njit
def survivors(n, p, g, c, params, inv):
    count=0
    for key in params:
        if passes(key,p[:n],g[:n],c[:n],inv):count+=1
    return count

out["boundaries"]={}
for group in out["0"]:
    p=np.array([chars.index(c) for c in text])
    g=np.array([int(c in group) for c in text])
    low,high=1,88
    while high-low>1:
        middle=(low+high)//2
        if survivors(middle,p,g,np.array(ct),keys,inverse):low=middle
        else:high=middle
    counts=[survivors(n,p,g,np.array(ct),keys,inverse) for n in (low,high)]
    assert counts[0] and counts[1]==0
    out["boundaries"][group]=dict(raw_last_pass=low,raw_first_fail=high,counts=counts)
out.update(keys=len(keys),scope="E4 raw[1,89) prefix and raw[89,119) extension. All target exposed. Heads and entry deck arbitrary, components separately tested. Old-to-new affine position updates. Random(1702) physical plant.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,screen,Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(len(keys),{case:{s:[len(v["prefix"]),len(v["whole"])] for s,v in out[case].items()} for case in ("plant","0","17")})
print(out["boundaries"])
