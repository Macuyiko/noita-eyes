"""Necessary shared-root assignment bound for the K37 offset survivors."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]
N, K, INF = 83, 37, 10000


@njit
def costs(row, d, s, start=0, end=1000):
    future = np.zeros((83, 83), dtype=np.int32)
    old = future.copy()
    for t in range(len(row) - 1, -1, -1):
        for p in range(83):
            q = (p + s) % 83
            h = (p - d) % 83
            for c in range(83):
                if c == row[t]:
                    old[c,p] = future[c,(q+d)%83] if p < 37 else 10000
                else:
                    # A different card can stay put before rotation, or be the partner.
                    v = future[c,q]
                    if h < 37 and d != 0:
                        v = min(v, int(start <= t < end) + future[c,(h+s)%83])
                    old[c,p] = v
        old, future = future, old
    return future


def bound(rows,d,s):
    total = sum(costs(np.array(r),d,s) for r in rows)
    cards, slots = linear_sum_assignment(total)
    return int(total[cards,slots].sum())


def control(d,s,lengths,rng):
    root = rng.sample(range(N),N)
    rows = []
    for n in lengths:
        deck=root.copy()
        row=[]
        for _ in range(n):
            h=rng.randrange(K)
            row.append(deck[h])
            j=(h+d)%N
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        rows.append(row)
        C=costs(np.array(row),d,s)
        assert sum(int(C[c,p]) for p,c in enumerate(root)) <= n
    assert bound(rows,d,s)<=sum(lengths)
    return hashlib.sha256(bytes(root)).hexdigest()


def main():
    src=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('naugam_offset_transfer.json')
    rows=list(json.loads(src.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    windows=json.loads(prior.read_bytes())['windows']
    pairs=sorted(set.intersection(*[{(x['d'],x['s']) for x in w['results'] if x['status']=='replayed'} for w in windows]))
    assert len(pairs)==276
    rng=random.Random(1428)
    plants=[control(d,s,list(map(len,rows)),rng) for d,s in [(1,36),(30,11),(33,8),(8,35)]]
    results={}
    for length in (3,12,25,50,137):
        prefix=[r[:length] for r in rows]
        budget=sum(map(len,prefix))
        vals=[bound(prefix,*p) for p in pairs]
        results[length]=dict(budget=budget,bounds=vals)
        print(length,budget,sum(v>budget for v in vals),min(vals),flush=True)
    # Retain the full-panel reachability constraints while charging only a
    # particular 16-cell interval. Per-panel weights can then share one root.
    tiled=[]
    for d,s in pairs:
        blocks=[]
        budgets=[]
        for row in rows:
            for t in range(0,len(row),16):
                n=min(16,len(row)-t)
                blocks.append(costs(np.array(row),d,s,t,t+n))
                budgets.append(n)
        A=np.array(blocks)
        forbidden=np.any(A>=INF,axis=0)
        A=np.minimum(A,137)
        w=np.ones(len(blocks),dtype=np.int64)
        best=None
        for iteration in range(24):
            matrix=np.einsum('i,ijk->jk',w,A,dtype=np.int64)
            matrix[forbidden]=10**9
            cards,slots=linear_sum_assignment(matrix)
            debt=A[:,cards,slots].sum(axis=1)-budgets
            excess=int(matrix[cards,slots].sum()-w@budgets)
            if best is None or excess>best['excess']:
                best=dict(excess=excess,weights=w.tolist(),forbidden=bool(forbidden[cards,slots].any()))
            if excess>0:break
            w=np.maximum(0,w+np.sign(debt)).astype(np.int64)
            if not np.any(w):break
        tiled.append(best)
    print('Tiled exclusions',sum(r['excess']>0 for r in tiled),flush=True)
    detail=[]
    for (d,s),result in zip(pairs,tiled):
        if result['excess']<=0:continue
        local=[p for p,row in json.loads(src.read_bytes())['full'].items() if bound([row],d,s)>len(row)]
        detail.append(dict(d=d,s=s,individual=local,external=bound([r[1:] for r in rows],d,s)))
    # Independent direct per-position simulation, tracking just card 60.
    raw=json.loads(src.read_bytes())['full']
    certificate={}
    for start in (0,1):
        slots={}
        for panel in ('E3','E4'):
            text=raw[panel][start:78]
            good=[]
            for root in range(83):
                positions={root}
                for c in text:
                    positions={(31+(h+7 if p==h else h if p==(h+7)%83 else p))%83
                               for p in positions for h in range(37) if (p==h)==(c==60)}
                if positions:good.append(root)
            assert good==np.flatnonzero(costs(np.array(text),7,31)[60]<INF).tolist()
            slots[panel]=good
        assert not set(slots['E3']).intersection(slots['E4'])
        certificate[start]=slots
    out=dict(detail=detail,card60=certificate,tiled=tiled,pairs=pairs,results=results,plants=plants,coords='raw0 inclusive header; prefixes [0,n), clipped at panel end',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))


if __name__=='__main__':
    main()
