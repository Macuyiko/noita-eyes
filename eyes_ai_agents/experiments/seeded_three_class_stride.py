"""Three successive glibc position shuffles, anonymous strided 25/25/10 classes."""
from collections import Counter
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import START, rows_for

HERE=Path(__file__).resolve().parent


def setup(seed):
    r=[seed]
    for _ in range(30):r.append(r[-1]*16807%2147483647)
    r+=r[:3]
    for i in range(34,344+12*82):r.append((r[i-31]+r[i-3])&0xffffffff)
    cursor=344;out=[]
    for _ in range(12):
        deck=list(range(83))
        for i in range(82,0,-1):
            j=(r[cursor]>>1)%(i+1);cursor+=1
            deck[i],deck[j]=deck[j],deck[i]
        out.append(deck)
    return np.array(out,np.uint8)


def charts():
    shapes=[]
    for size in set(permutations((25,25,10))):
        for order in permutations(range(3)):
            shapes.append(tuple(np.repeat(order,size))+(-1,)*23)
    coordinates=np.array([[(pow(s,-1,83)*(h-a))%83 for h in range(83)]
                          for s in range(1,42) for a in range(83)],np.uint8)
    return coordinates,np.array(sorted(shapes),np.int8)


def geometry(stream,fresh):
    return ((stream[:3],stream[3:12]) if fresh else
            (stream[1:4],np.repeat(stream[:1],9,axis=0)))


@njit
def scan(ct,lengths,roots,moves,coords,shapes):
    slots=np.empty_like(roots)
    for p in range(len(lengths)):
        for h in range(83):slots[p,roots[p,h]]=h
    counts=np.zeros(3,np.int64);found=[]
    for i in range(len(coords)):
        q=coords[i];valid=True
        for p in range(len(lengths)):
            if q[slots[p,ct[p,0]]]>=60:
                valid=False;break
        if not valid:continue
        counts[0]+=len(shapes)
        for j in range(len(shapes)):
            shape=shapes[j];valid=True
            for p in range(len(lengths)):
                k=shape[q[slots[p,ct[p,0]]]]
                if q[moves[k,slots[p,ct[p,1]]]]>=60:
                    valid=False;break
            if not valid:continue
            counts[1]+=1
            for p in range(len(lengths)):
                state=slots[p].copy()
                for t in range(lengths[p]):
                    h=state[ct[p,t]];k=shape[q[h]]
                    if k<0:
                        valid=False;break
                    state=moves[k,state]
                if not valid:break
            if valid:counts[2]+=1;found.append((i,j))
    return counts,found


def pack(rows):
    ct=np.zeros((len(rows),max(map(len,rows))),np.uint8)
    for p,row in enumerate(rows):ct[p,:len(row)]=row
    return ct,np.array(list(map(len,rows)))


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    q,sh=charts();actual=pack(rows);rng=random.Random(1661);plants=[]
    for i in range(4):
        seed=START+3+7*i;stream=setup(seed)
        assert stream[:2].tolist()==rows_for(seed)
        fresh=i%2;mv,root=geometry(stream,fresh)
        a=rng.randrange(len(q));j=rng.randrange(len(sh));classes=sh[j,q[a]]
        heads=np.flatnonzero(classes>=0).tolist();lookup=rng.choices(heads,k=83)
        ct=[];truth=[]
        for p,row in enumerate(rows):
            d=root[p].copy();enc=[];pt=[]
            for c in row:
                h=lookup[c];pt.append(h);enc.append(int(d[h]));d=d[np.argsort(mv[classes[h]])]
            ct.append(enc);truth.append(pt)
        hits=[]
        for test in range(START,START+32):
            other=setup(test)
            for mode in range(2):
                m,rt=geometry(other,mode)
                _,fits=scan(*pack(ct[:-1]),rt,m,q,sh)
                for x,y in fits:
                    d=rt[-1].copy();got=[]
                    for c in ct[-1]:
                        h=d.tolist().index(c);k=sh[y,q[x,h]]
                        if k<0:break
                        got.append(h);d=d[np.argsort(m[k])]
                    hits.append([test,mode,x,y,got==truth[-1]])
        assert [seed,fresh,a,j,True] in hits
        plants.append(dict(hits=hits,key_hash=hashlib.sha256(bytes(stream.flatten().tolist()+classes.astype(np.uint8).tolist()+lookup)).hexdigest()))
    totals=np.zeros((2,3),np.int64);found=[]
    for seed in range(START,START+4096):
        stream=setup(seed)
        for mode in range(2):
            mv,rt=geometry(stream,mode);counts,fits=scan(*actual,rt,mv,q,sh)
            totals[mode]+=counts;found.extend([seed,mode,x,y] for x,y in fits)
    paths=[source,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(start=START,seeds=4096,charts=len(q)*len(sh),counts=totals.tolist(),found=found,controls=plants,
        coords='raw0 nine shared or successive panel roots in corpus order; full previously exposed; synthetic E5 held out',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
    print(len(q)*len(sh),totals.tolist(),len(found),[len(x['hits']) for x in plants])


if __name__=='__main__':main()
