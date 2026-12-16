"""Exhaust affine triggers for the paired stutter windows."""

import gzip
import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
WINDOWS = (("E4","E5",32,40),("E4","E5",25,44),("E1","W1",25,40))
CORPUS = ROOT/"data/corpus.json"
BASE = HERE.parent/"r3_affine_trigger"
SHAPE = HERE.parent/"r3_shape_recovery/1.json"
INV = [0]+[pow(i,-1,P) for i in range(1,P)]
LOW = np.uint64(0xffffffffffffffff)
HIGH = np.uint64((1<<19)-1)


@njit
def occupied_slot(r):
    one = np.uint64(1)
    if r < 64:
        return one<<np.uint64(r),np.uint64(0)
    return np.uint64(0),one<<np.uint64(r-64)


@njit
def windows(k):
    tables = np.zeros((P,P,2),dtype=np.uint64)
    for a in range(1,P):
        for b in range(P):
            for h in range(1,k):
                r = (a*h+b)%P
                x,y = occupied_slot(r)
                tables[a,b,0] |= x
                tables[a,b,1] |= y
    return tables


@njit
def match(low,high):
    labels = len(low)
    owner = np.full(P,-1,np.int32)
    chosen = np.full(labels,-1,np.int32)
    reached = np.empty(P,np.int32)
    queue = np.empty(labels,np.int32)
    queued = np.zeros(labels,np.int32)
    for a in range(labels):
        head,tail,free = 0,1,-1
        seen_low = np.uint64(0)
        seen_high = np.uint64(0)
        epoch = a+1
        queue[0] = a
        queued[a] = epoch
        while head < tail and free < 0:
            c = queue[head]
            head += 1
            for side in range(2):
                options = (low[c]&~seen_low) if side == 0 else (high[c]&~seen_high)
                while options:
                    first = options&(~options+np.uint64(1))
                    options ^= first
                    r = int(math.log2(float(first)))+64*side
                    if side == 0:
                        seen_low |= first
                    else:
                        seen_high |= first
                    reached[r] = c
                    if owner[r] < 0:
                        free = r
                        break
                    prev = owner[r]
                    if queued[prev] != epoch:
                        queue[tail] = prev
                        tail += 1
                        queued[prev] = epoch
                if free >= 0:
                    break
        if free < 0:
            return False
        while free >= 0:
            c = reached[free]
            owner[free] = c
            old = chosen[c]
            chosen[c] = free
            free = old
    return True


@njit
def visit(rows,t,a,b,s,u,v,mask,table,low,high):
    if t == len(rows):
        return mask if match(low,high) else -1
    x,y = rows[t]
    lx,ly = low[x],low[y]
    hx,hy = high[x],high[y]
    normal0,normal1 = table[a,b,0],table[a,b,1]
    low[x] &= normal0
    high[x] &= normal1
    low[y] &= normal0
    high[y] &= normal1
    if (low[x] or high[x]) and (low[y] or high[y]):
        candidate = visit(rows,t+1,a,(b+a*s)%P,s,u,v,mask,table,low,high)
        if candidate >= 0:
            return candidate
    low[x],low[y] = lx,ly
    high[x],high[y] = hx,hy
    if x == y:
        lo,hi = occupied_slot(b)
        if lx&lo or hx&hi:
            low[x],high[x] = lo,hi
            candidate = visit(rows,t+1,a*u%P,(b+a*v)%P,s,u,v,mask|(1<<t),table,low,high)
            low[x],high[x] = lx,hx
            if candidate >= 0:
                return candidate
    return -1


@njit
def allowed(raw,n,s,u,v,table):
    return visit(raw,0,1,0,s,u,v,0,table,np.full(n,LOW,np.uint64),np.full(n,HIGH,np.uint64))


@njit(parallel=True)
def sweep(compact,keys,lengths,table,a0,a1,a2):
    out = np.full((len(keys),3),-2,np.int32)
    for i in prange(len(keys)):
        s,u,v = keys[i]
        pairs = (a0,a1,a2)
        for j in range(len(pairs)):
            mask = allowed(pairs[j],lengths[j],s,u,v,table)
            out[i,j] = mask
            if mask < 0:
                break
    return out


def observe(rows):
    data = []
    for p,q,left,right in WINDOWS:
        x,y = rows[p][left:right],rows[q][left:right]
        labels = {v:i for i,v in enumerate(sorted(set(x+y)))}
        data.append((np.array([(labels[a],labels[b]) for a,b in zip(x,y,strict=True)],np.int32),len(labels)))
    return data


def control(k,baseline):
    rng = random.Random(116200+k)
    s,u,d = (31,2,51) if k == 27 else (37,2,41)
    v = -u*d%P
    q = rng.sample(range(P),P)
    tapes = {n:[(rng.randrange(1,k) if h >= k else h) for h in body]
             for n,body in baseline["tapes"].items()}
    rows = {}
    for name,tape in tapes.items():
        deck = q.copy()
        output = [rng.randrange(P)]
        for h in tape:
            output.append(deck[h])
            deck = [deck[(u*j+v)%P] if h == 0 else deck[(j+s)%P] for j in range(P)]
        rows[name] = output
    table = windows(k)
    local = [int(allowed(seq,size,s,u,v,table)) for seq,size in observe(rows)]
    assert min(local) >= 0
    return dict(k=k,rule=[s,u,v],chart=q,tapes=tapes,rows=rows,masks=local)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    set_num_threads(16)
    source = json.loads(CORPUS.read_bytes())
    rows = source["full"]
    assert sum(map(len,rows.values())) == 1036
    base = json.loads(SHAPE.read_bytes())
    controls = [control(k,base) for k in (27,37)]
    observed = observe(rows)
    matrices = {}
    summary = {}
    for k in (27,37):
        earlier = gzip.open(BASE/f"external{k}.txt.gz","rt",encoding="utf-8")
        with earlier:
            prior = {tuple(a[:3]):bool(a[-1]) for a in (list(map(int,line.split())) for line in earlier)}
        keys = sorted((s,u,v) for s in range(k,85-k) for u in range(1,P) for v in range(1,P)
                      if (-v*INV[u])%P >= k)
        assert set(keys) == set(prior) and len(keys) == len(set(keys))
        n = np.array([m for _,m in observed],np.int32)
        a = np.array(keys,np.int32)
        out = sweep(k,a,n,windows(k),*[x for x,_ in observed])
        keep = np.array([prior[x] for x in keys],np.bool_)
        matrices[f"keys{k}"] = a
        matrices[f"masks{k}"] = out
        summary[k] = dict(legal=len(keys),n1092_survives=int(keep.sum()),
                          failure=[int(np.count_nonzero(out[:,j] == -1)) for j in range(3)],
                          survivors=int(np.count_nonzero(out[:,-1] >= 0)),
                          remaining_both=int(np.count_nonzero((out[:,-1] >= 0)&keep)),
                          no_graph_assumption=0)
        print(k,summary[k],flush=True)
    path = HERE/"masks.npz"
    np.savez_compressed(path,**matrices)
    files = (CORPUS,SHAPE,Path(__file__),HERE/"PLAN.md",path,
             *[BASE/f"external{k}.txt.gz" for k in (27,37)])
    receipt = dict(windows=WINDOWS,summary=summary,controls=controls,
                   hashes={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in files})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
