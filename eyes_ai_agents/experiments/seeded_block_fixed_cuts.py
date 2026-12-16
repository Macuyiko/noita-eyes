"""Two anonymous class rows, each a cut within a 16-slot departure block."""
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


@njit
def explore(flat,ends,moves,slots,times,tags,assign,count,cap):
    if count[0]>=cap:return -1
    count[0]+=1
    while True:
        freq=np.zeros(83,np.int64);changed=False
        for i in range(len(times)):
            while times[i]<ends[i+1]:
                h=slots[i,flat[times[i]]]
                if tags[h]==-1:return 0
                tags[h]=1
                possible=0;last=0
                for k in range(2):
                    if (assign[h]<0 or assign[h]==k) and tags[moves[k,h]]!=1:
                        possible+=1;last=k
                if possible==0:return 0
                if possible==2:
                    freq[h]+=1;break
                if assign[h]<0:changed=True
                assign[h]=last;tags[moves[last,h]]=-1
                slots[i]=moves[last,slots[i]]
                times[i]+=1
        if changed:continue
        if freq.max()==0:return 1
        h=np.argmax(freq)
        for k in range(2):
            nxt=assign.copy();nxt[h]=k
            tt=tags.copy()
            res=explore(flat,ends,moves,slots.copy(),times.copy(),tt,nxt,count,cap)
            if res==1:
                assign[:]=nxt;tags[:]=tt
            if res!=0:return res
        return 0


def solve(rows,root,moves,heads,cap=20000):
    flat=np.concatenate(rows);ends=np.cumsum([0]+list(map(len,rows)))
    slots=np.tile(np.argsort(root),(len(rows),1))
    tags=np.zeros(83,np.int8) if heads is None else np.where(heads,1,-1).astype(np.int8)
    assign=np.full(83,-1,np.int8);count=np.zeros(1,np.int64)
    status=explore(flat,ends,moves,slots,ends[:-1].copy(),tags,assign,count,cap)
    if status==1:
        for row in rows:
            deck=root.copy()
            for c in row:
                h=int(np.flatnonzero(deck==c)[0]);k=int(assign[h])
                assert tags[h]==1 and k in (0,1) and tags[moves[k,h]]==-1
                deck=deck[np.argsort(moves[k])]
    return [int(status),int(count[0]),assign.tolist() if status==1 else None]


def tiny_audit():
    rng=random.Random(1654)
    counts=[0,0]
    for _ in range(100):
        moves=np.array([rng.sample(range(6),6)+list(range(6,83)) for _ in range(2)])
        root=np.arange(83)
        rows=[[rng.randrange(6) for _ in range(rng.randrange(2,7))] for _ in range(2)]
        truth=False
        for mask in range(64):
            read=set();reserve=set()
            for row in rows:
                deck=list(range(6))
                for card in row:
                    h=deck.index(card);m=moves[(mask>>h)&1,:6]
                    read.add(h);reserve.add(int(m[h]))
                    deck=[deck[j] for j in np.argsort(m)]
            if read.isdisjoint(reserve):
                truth=True;break
        assert solve(rows,root,moves,None)[0]==int(truth)
        counts[int(truth)]+=1
    return counts


def main():
    src=HERE.parent/'data/corpus.json';rows=list(json.loads(src.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    prior=HERE/'seeded_block_joint_route.json'
    results=[];controls=[]
    for index,r in enumerate(json.loads(prior.read_bytes())['records']):
        seed=r['seed'];off=r['offset'];root,base=map(np.array,rows_for(seed))
        block=(off+np.arange(16))%83;heads=np.zeros(83,bool);heads[r['heads']]=True
        variants=[]
        for d in range(16):
            m=base.copy();m[block]=base[np.roll(block,-d)];variants.append(m)
        pairs=[]
        for a,b in combinations(range(16),2):
            moves=np.array([variants[a],variants[b]])
            fixed=solve(rows,root,moves,heads);free=solve(rows,root,moves,None)
            retry=solve(rows,root,moves,None,2000000) if free[0]==-1 else None
            pairs.append([a,b,fixed,free,retry])
        results.append(dict(seed=seed,offset=off,pairs=pairs))
        if index<4:
            rng=random.Random(1654+index)
            a,b=rng.sample(range(16),2);moves=np.array([variants[a],variants[b]])
            actions={};outside=set()
            for h in rng.sample(range(83),83):
                k=rng.randrange(2);dest=moves[k,h]
                if h==dest or dest in actions or h in outside:continue
                actions[h]=k;outside.add(dest)
            lookup=rng.choices(list(actions),k=83);plant=[]
            for row in rows:
                deck=root.copy();out=[]
                for c in row:
                    h=lookup[c];out.append(deck[h]);deck=deck[np.argsort(moves[actions[h]])]
                plant.append(out)
            control=solve(plant,root,moves,None)
            assert control[0]!=0
            given=solve(plant,root,moves,np.isin(np.arange(83),list(actions)))
            assert given[0]!=0
            controls.append(dict(seed=seed,cuts=[a,b],free=control,fixed=given,key_hash=hashlib.sha256(bytes(root.tolist()+moves.flatten().tolist()+[actions.get(h,2) for h in range(83)]+lookup)).hexdigest()))
        print(index,[[sum(p[j][0]==v for p in pairs) for v in (0,-1,1)] for j in (2,3)],flush=True)
    files=[src,prior,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,controls=controls,tiny_no_yes=tiny_audit(),coords='raw0 all nine shared entry, 1036 target observations previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':
    main()
