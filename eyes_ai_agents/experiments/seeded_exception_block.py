"""Direct read/reserve contradictions before cards first reach a freely chosen exception block."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent
START=1602763853
COUNT=4096


@njit
def scan(slots,base,seen,width):
    results=np.zeros(83,np.int64)
    for offset in range(83):
        read=np.zeros(83,np.bool_)
        reserve=np.zeros(83,np.bool_)
        for c in range(83):
            pos=slots[c]
            for t in range(len(seen)):
                exceptional=(pos-offset)%83<width
                if seen[t,c]:
                    read[pos]=True
                    if not exceptional:
                        reserve[base[pos]]=True
                if exceptional:
                    break
                pos=base[pos]
            if np.any(read & reserve):
                results[offset]=1
                break
        if results[offset]==0:
            # One complete untouched base cycle is impossible by N1641 for these real panels.
            visited=np.zeros(83,np.bool_)
            for pos in range(83):
                if visited[pos]:continue
                h=pos;hit=False
                while not visited[h]:
                    visited[h]=True
                    hit |= (h-offset)%83<width
                    h=base[h]
                if not hit:
                    results[offset]=2
                    break
    return results


def occurrences(rows):
    seen=np.zeros((max(map(len,rows)),83),dtype=np.bool_)
    for row in rows:
        for t,c in enumerate(row):seen[t,c]=True
    return seen


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    rows=list(data.values());assert sum(map(len,rows))==1036
    seen=occurrences(rows)
    totals=np.zeros(3,np.int64);distribution={};examples=[];plants=[]
    for seed in range(START,START+COUNT):
        root,base=rows_for(seed);slots=np.argsort(root);base=np.array(base)
        codes=scan(slots,base,seen,16)
        counts=np.bincount(codes,minlength=3)
        totals+=counts;n=int(counts[0]);distribution[n]=distribution.get(n,0)+1
        if n and len(examples)<10:
            examples.append((seed,np.flatnonzero(codes==0).tolist()))
        if seed<START+4:
            rng=random.Random(seed+1651);off=rng.randrange(83)
            block=[(off+i)%83 for i in range(16)]
            perm=np.arange(83);perm[block]=rng.sample(block,16)
            moves=[base,base[perm]]
            heads=[];groups=[]
            for h in rng.sample(range(83),83):
                k=rng.randrange(2)
                if moves[k][h]==h or moves[k][h] in heads or any(moves[g][j]==h for j,g in zip(heads,groups)):continue
                heads.append(h);groups.append(k)
            synthetic=[]
            for row in rows:
                deck=root.copy();out=[]
                for _ in row:
                    j=rng.randrange(len(heads));out.append(deck[heads[j]])
                    deck=np.array(deck)[np.argsort(moves[groups[j]])].tolist()
                synthetic.append(out)
            assert all(a!=b for row in synthetic for a,b in zip(row,row[1:]))
            control=int(scan(slots,base,occurrences(synthetic),16)[off])
            assert control!=1  # cycle exclusion is specific to the target
            plants.append(dict(seed=seed,offset=off,key_hash=hashlib.sha256(bytes(root+base.tolist()+perm.tolist()+heads+groups)).hexdigest()))
    out=dict(seed_start=START,count=COUNT,width=16,counts=totals.tolist(),survivors_per_seed=distribution,examples=examples,plants=plants,
             coordinates='all nine raw0, full corpus preexposed; departure exception block circular, old-to-new base, first FY output lists slot-to-label',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),HERE/'crib_seed_unknown_classes.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(totals,distribution.get(0,0),examples[:1])


if __name__=='__main__':
    main()
