"""Exact pairwise common-clock prefix capacity with 40 or 41 nonadjacent heads."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036

def layouts(k):
    # Gaps = 2 plus a weak composition of 83-2k into k boxes, modulo rotation.
    forms=set()
    for bins in itertools.combinations_with_replacement(range(k),83-2*k):
        forms.add(min(tuple(sorted((x-shift)%k for x in bins)) for shift in set(bins)))
    for bins in sorted(forms):
        gaps=[2+bins.count(j) for j in range(k)]
        h=np.zeros(83,dtype=np.uint8)
        h[np.cumsum([0]+gaps[:-1])]=1
        yield h

@njit
def allowed(h,a,b,n):
    m=len(h)
    ok=np.ones((m,m),np.uint8)
    for i in range(n):
        for j in range(m):
            if not h[(j-i)%m]:
                ok[a[i],j]=0
                ok[b[i],j]=0
    return ok

def key(h,a,b,n):
    ok=allowed(h,a,b,n)
    if not ok.any(axis=1).all():return None
    ids,slots=linear_sum_assignment(1-ok)
    if not ok[ids,slots].all():return None
    root=np.empty(len(h),dtype=int);root[slots]=ids
    for row in (a,b):
        for t,c in enumerate(row[:n]):
            assert h[(slots[c]-t)%len(h)] and root[slots[c]]==c
    return root.tolist()

def deadline(a,b):
    seen={}
    for t,(x,y) in enumerate(zip(a,b)):
        for c in (x,y):
            if any((t-s)%83 in (1,82) for s in seen.get(c,[])):return t
        for c in (x,y):seen.setdefault(c,[]).append(t)
    return min(len(a),len(b))

def scan(a,b,sets):
    limit=deadline(a,b);best=-1;w=None
    for h in sets:
        if best==limit:break
        if key(h,a,b,best+1) is None:continue
        lo=best+1;hi=limit
        while lo<hi:
            mid=(lo+hi+1)//2
            if key(h,a,b,mid) is None:hi=mid-1
            else:lo=mid
        best=lo;w=dict(root=key(h,a,b,best),heads=np.flatnonzero(h).tolist())
    w["hash"]=hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()
    return dict(length=best,upper=limit,key=w)

rng=np.random.default_rng(1690)
plantkeys=[]
for n in (5,7):
    for _ in range(12):
        h=np.zeros(n,dtype=np.uint8);h[[0,2]]=1
        deck=rng.permutation(n);a,b=[rng.integers(n,size=6) for _ in range(2)]
        truth=any(all(h[(perm[c]-t)%n] for row in (a,b) for t,c in enumerate(row)) for perm in itertools.permutations(range(n)))
        assert (key(h,a,b,6) is not None)==truth
sets={k:list(layouts(k)) for k in (41,40)}
for k,ss in sets.items():
    for _ in range(8):
        h=ss[rng.integers(len(ss))];root=rng.permutation(83)
        a,b=[root[(rng.choice(np.flatnonzero(h),100)+np.arange(100))%83] for _ in range(2)]
        assert key(h,a,b,100) is not None
        plantkeys.append(hashlib.sha256(h.tobytes()+root.tobytes()).hexdigest())
results={}
for start in (0,1):
    for u,v in itertools.combinations(rows,2):
        a,b=np.array(rows[u][start:]),np.array(rows[v][start:])
        results[f"{start}/{u}/{v}"]={k:scan(a,b,ss) for k,ss in sets.items()}
for tag,rs in results.items():
    if tag.startswith("1/") and ("E1/W1" in tag or "E4/E5" in tag):print(tag,[(k,r["length"],r["upper"]) for k,r in rs.items()])
print("layouts",{k:len(v) for k,v in sets.items()})
print("tight",{(s,k):sum(rs[k]["upper"]==rs[k]["length"] for tag,rs in results.items() if tag.startswith(str(s)+"/")) for s in (0,1) for k in sets})
# Construct narrower alphabets by deleting slots and refitting the whole deck.
narrow={}
for u,v,stop in [("E1","W1",67),("E4","E5",43),("E4","E5",72)]:
    a,b=np.array(rows[u][1:]),np.array(rows[v][1:])
    n=stop-1
    best=None
    for h in sets[40]:
        if key(h,a,b,n) is None:continue
        test=h.copy()
        for x in np.flatnonzero(h):
            test[x]=0
            if key(test,a,b,n) is None:test[x]=1
        if best is None or sum(test)<len(best["heads"]):
            best=dict(heads=np.flatnonzero(test).tolist(),root=key(test,a,b,n))
    best["hash"]=hashlib.sha256(json.dumps(best,sort_keys=True).encode()).hexdigest()
    narrow[f"{u}/{v}/1:{stop}"]=best
    print("subset",u,v,stop,len(best["heads"]))
out=dict(narrow=narrow,results=results,plants=plantkeys,layouts={k:len(v) for k,v in sets.items()},scope="Raw [start,start+length) separately per pair, offset-normalized common deck, +1 clock, distinct fixed heads with universal no doubles. Exposed prefixes fitted per pair.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
