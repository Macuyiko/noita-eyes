"""Free per-cell choice of one globally applied cut; fixed physical heads and root."""
from itertools import combinations, product
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


@njit
def remaining(row,moves,heads):
    n=len(heads)
    tab=np.full((len(row)+1,n,2),np.uint64(0xffffffffffffffff))
    for t in range(len(row),-1,-1):
        for h in range(n):
            if t<len(row):
                for w in range(2):
                    v=np.uint64(0)
                    for k in range(len(moves)):
                        v|=tab[t+1,moves[k,h],w]
                    tab[t,h,w]=v
                if not heads[h]:
                    c=row[t];tab[t,h,c//64]&=~(np.uint64(1)<<np.uint64(c%64))
            if t and heads[h]:
                c=row[t-1];tab[t,h,c//64]&=~(np.uint64(1)<<np.uint64(c%64))
    return tab


@njit
def visit(t,slots,moves,tab,count,cap,word):
    for c,h in enumerate(slots):
        if not (tab[t,h,c//64] & (np.uint64(1)<<np.uint64(c%64))):return 0
    if t==len(word):return 1
    if count[0]>=cap:return -1
    count[0]+=1
    for k in range(len(moves)):
        word[t]=k
        r=visit(t+1,moves[k,slots],moves,tab,count,cap,word)
        if r!=0:return r
    return 0


def check(row,root,moves,heads):
    row=np.array(row);tab=remaining(row,moves,heads)
    word=np.zeros(len(row),np.int64);count=np.zeros(1,np.int64)
    status=visit(0,np.argsort(root),moves,tab,count,10000,word)
    if status==1:
        deck=root.copy()
        for c,k in zip(row,word):
            h=np.flatnonzero(deck==c)[0]
            assert heads[h] and not heads[moves[k,h]]
            deck=deck[np.argsort(moves[k])]
    return [int(status),int(count[0]),word.tolist() if status==1 else None]


def main():
    src=HERE.parent/'data/corpus.json';rows=json.loads(src.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=HERE/'seeded_block_joint_route.json'
    rng=random.Random(1655);tiny=[0,0]
    for _ in range(100):
        moves=np.array([rng.sample(range(6),6) for _ in range(2)])
        root=np.array(rng.sample(range(6),6));head=np.array([bool(rng.randrange(2)) for _ in root])
        row=[rng.randrange(6) for _ in range(4)]
        ok=False
        for word in product(range(2),repeat=4):
            deck=root.tolist()
            for c,k in zip(row,word):
                h=deck.index(c)
                if not head[h] or head[moves[k,h]]:break
                deck=[deck[j] for j in np.argsort(moves[k])]
            else:ok=True;break
        assert check(row,root,moves,head)[0]==int(ok)
        tiny[int(ok)]+=1
    out=[];plants=[]
    for i,rec in enumerate(json.loads(prior.read_bytes())['records']):
        root,base=map(np.array,rows_for(rec['seed']))
        block=(rec['offset']+np.arange(16))%83;heads=np.zeros(83,bool);heads[rec['heads']]=True
        variants=[]
        for d in range(16):
            m=base.copy();m[block]=base[np.roll(block,-d)];variants.append(m)
        records=[]
        for cuts in [*combinations(range(16),2),tuple(range(16))]:
            moves=np.array([variants[d] for d in cuts]);answers={}
            for n,row in rows.items():
                answers[n]=check(row,root,moves,heads)
                if answers[n][0]==0:break
            records.append(dict(cuts=cuts,panels=answers))
        full=records[-1]
        full['retries']={}
        full['first_move_conflicts']={}
        for n,answer in list(full['panels'].items()):
            if answer[0]==-1:
                for retry in range(8):
                    order=random.Random(165500+retry).sample(range(16),16)
                    extra=check(rows[n],root,np.array(variants)[order],heads)
                    full['retries'].setdefault(n,[]).append(extra[:2])
                    if extra[0]!=-1:
                        if extra[0]==1:extra[2]=[order[k] for k in extra[2]]
                        full['panels'][n]=extra
                        break
            if answer[0]==0 and answer[1]==1:
                tab=remaining(np.array(rows[n]),np.array(variants),heads)
                misses=[]
                for move in variants:
                    pos=move[np.argsort(root)]
                    misses.append([c for c,h in enumerate(pos) if not ((int(tab[1,h,c//64])>>(c%64))&1)])
                assert all(misses)
                covers={0:[]}
                for c in range(83):
                    mask=sum(1<<d for d,cs in enumerate(misses) if c in cs)
                    for old,cs in list(covers.items()):
                        new=old|mask
                        if new not in covers or len(cs)+1<len(covers[new]):
                            covers[new]=cs+[c]
                full['first_move_conflicts'][n]=dict(cards=covers[65535],failed_by_cut=misses)
        if i<4:
            moves=np.array(variants[:2]);plant=[]
            for row in rows.values():
                deck=root.copy();ct=[]
                for _ in row:
                    legal=[(h,k) for h in rec['heads'] for k,m in enumerate(moves) if not heads[m[h]]]
                    h,k=rng.choice(legal);ct.append(int(deck[h]));deck=deck[np.argsort(moves[k])]
                plant.append(ct)
            controls=[check(row,root,moves,heads) for row in plant]
            assert all(v[0]!=0 for v in controls)
            plants.append(dict(statuses=[v[:2] for v in controls],key_hash=hashlib.sha256(bytes(root.tolist()+moves.flatten().tolist()+rec['heads'])).hexdigest()))
        out.append(dict(seed=rec['seed'],offset=rec['offset'],records=records))
        print(i,[min(v[0] for v in r['panels'].values()) for r in records[-1:]],flush=True)
    files=[src,prior,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,plants=plants,tiny=tiny,coordinates='raw0 nine full previously exposed panels; stop a case on any exhaustive panel failure',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':
    main()
