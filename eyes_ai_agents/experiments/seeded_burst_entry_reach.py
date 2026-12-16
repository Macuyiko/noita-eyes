"""Exact subset reachability for the only divergent N1666 stutter word pair."""
from pathlib import Path
import hashlib
from itertools import product
import json
import random

import numpy as np
from numba import njit
from seeded_three_class_stride import setup

HERE=Path(__file__).resolve().parent


@njit
def maps(moves,depth):
    n=moves.shape[1];states=np.arange(n,dtype=np.uint8).reshape((1,n))
    for _ in range(depth):
        children=np.empty((len(states)*len(moves),n),dtype=np.uint8)
        for i in range(len(states)):
            for k in range(len(moves)):
                for h in range(n):children[len(moves)*i+k,h]=moves[k,states[i,h]]
        states=children
    return states


@njit
def hashes(states,slots,salt):
    result=np.zeros(len(states),np.uint64)
    for i in range(len(states)):
        key=np.uint64(0)
        for h in slots:key^=salt[states[i,h]]
        result[i]=key
    return result


@njit
def lookup_table(keys):
    n=1
    while n<2*len(keys):n*=2
    table=np.full(n,-1,np.int32);link=np.full(len(keys),-1,np.int32)
    for i,key in enumerate(keys):
        b=int(key & np.uint64(n-1))
        link[i]=table[b];table[b]=i
    return table,link


@njit
def join(states,source,salt,keys,table,link):
    hits=[]
    for i,key in enumerate(hashes(states,source,salt)):
        pos=table[int(key & np.uint64(len(table)-1))]
        while pos>=0:
            if key==keys[pos]:hits.append((i,pos))
            pos=link[pos]
    return hits


def digits(idx,depth,n=3):
    out=[]
    for _ in range(depth):
        out.append(idx%n);idx//=n
    return out[::-1]


def candidates(moves,fwd,src,depth,target,salt):
    # Backward generation order is reversed to recover the chronological suffix.
    inv=np.argsort(moves,axis=1).astype(np.uint8)
    back=maps(inv,depth);keys=hashes(back,target,salt);table,link=lookup_table(keys)
    for cut in range(moves.shape[1]):
        start=(src+cut)%moves.shape[1]
        for a,b in join(fwd,start,salt,keys,table,link):
            if sorted(fwd[a,start])!=sorted(back[b,target]):continue
            yield cut,int(a),int(b)


def small():
    rng=np.random.default_rng(1667)
    for _ in range(12):
        moves=np.array([rng.permutation(7) for _ in range(3)],np.uint8)
        src=rng.choice(7,3,replace=False);dest=rng.choice(7,3,replace=False)
        # Deliberately force every fingerprint to collide.
        got=set(candidates(moves,maps(moves,2),src,2,dest,np.zeros(7,np.uint64)))
        expected=set()
        for cut,a,b in product(range(7),range(9),range(9)):
            s=(src+cut)%7
            for k in digits(a,2)+digits(b,2)[::-1]:s=moves[k,s]
            if sorted(s)==sorted(dest):expected.add((cut,a,b))
        assert got==expected


def main():
    small()
    srcfile=HERE.parent/'data/corpus.json';data=json.loads(srcfile.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    prior=HERE/'seeded_burst_finalist.json';old=json.loads(prior.read_bytes())
    stream=setup(old['seed']);moves=stream[1:4];slots=np.argsort(stream[0])
    rows=[data['E1'],data['W1']]
    histories=[]
    for word in old['words']:
        states=[np.arange(83)]
        for k in word:states.append(moves[k,states[-1]])
        histories.append(states)
    fixed=[np.flatnonzero(histories[0][t]==histories[1][t]) for t in (4,12)]
    early=np.unique(rows[0][29:33]);late=np.unique(rows[0][37:50])
    assert len(late)==len(fixed[1])==10
    fwd=maps(moves,12);rng=np.random.default_rng(1667)
    salt=rng.bit_generator.random_raw(83)
    # Embed a second source set as a true preimage of this same target.
    pc=7;pa=12345;pb=54321
    planted=fixed[1].copy()
    for k in reversed(digits(pa,12)+digits(pb,13)[::-1]):
        planted=np.argsort(moves[k])[planted]
    planted=(planted-pc)%83
    back=maps(np.argsort(moves,axis=1).astype(np.uint8),13)
    keys=hashes(back,fixed[1],salt);table,link=lookup_table(keys)
    assert (pa,pb) in join(fwd,(planted+pc)%83,salt,keys,table,link)
    records=[];hash_hits=0
    for cut in range(83):
        initial=(slots+cut)%83
        for a,b in join(fwd,initial[late],salt,keys,table,link):
            hash_hits+=1
            if sorted(fwd[a,initial[late]])!=sorted(back[b,fixed[1]]):continue
            word=digits(a,12)+digits(b,13)[::-1]
            state=initial.copy()
            for k in word:state=moves[k,state]
            assert sorted(state[late])==sorted(fixed[1])
            early_slots=state[early]
            ok=all(h in fixed[0] for h in early_slots)
            records.append(dict(cut=cut,history=word,early_ok=ok,early_slots=early_slots.tolist()))
    files=[srcfile,prior,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(seed=old['seed'],fixed=[x.tolist() for x in fixed],records=records,hash_hits=hash_hits,plant=dict(cut=pc,left=pa,right=pb,source=planted.tolist()),coords='raw0:25 free class choices, arbitrary initial rotation, E1/W1 raw29:33 and raw37:50 pre-exposed ties',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print('fixed',fixed,'hits',hash_hits,'exact',len(records),'early',sum(r['early_ok'] for r in records),'uncut',sum(r['cut']==0 for r in records))


if __name__=='__main__':main()
