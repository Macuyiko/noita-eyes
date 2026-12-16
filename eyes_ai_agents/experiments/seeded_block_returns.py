"""Common readable/reserve propagation on full individual card paths through a free block."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from seeded_exception_block import COUNT, START, occurrences, rows_for, scan

HERE=Path(__file__).resolve().parent


@njit
def filter_cell(v,t,row,tags):
    if t<len(row):
        c=row[t];bit=~(np.uint64(1)<<np.uint64(c%64))
        for h in range(83):
            if tags[h]==-1:v[h,c//64]&=bit
    if t:
        c=row[t-1];bit=~(np.uint64(1)<<np.uint64(c%64))
        for h in range(83):
            if tags[h]==1:v[h,c//64]&=bit


@njit
def derive(slots,base,offset,flat,ends,tags):
    block=(np.arange(83)-offset)%83<16
    for rounds in range(85):
        last=tags.copy()
        for h in range(83):
            j=base[h]
            if not block[h]:
                if tags[h]==1 and tags[j]==1:return False
                if tags[h]==1:tags[j]=-1
                if tags[j]==1:tags[h]=-1
        for p in range(len(ends)-1):
            row=flat[ends[p]:ends[p+1]]
            forward=np.zeros((len(row)+1,83,2),np.uint64)
            for c,h in enumerate(slots):
                forward[0,h,c//64]|=np.uint64(1)<<np.uint64(c%64)
            for t in range(len(row)+1):
                f=forward[t]
                filter_cell(f,t,row,tags)
                if t==len(row):break
                u=np.zeros(2,np.uint64)
                for h in range(83):
                    if block[h]:u|=f[h]
                for h in range(83):
                    forward[t+1,base[h]]=u if block[h] else f[h]
            suffix=np.full((83,2),np.uint64(0xffffffffffffffff))
            for t in range(len(row),-1,-1):
                filter_cell(suffix,t,row,tags)
                for before in range(2):
                    i=t-before
                    if i<0 or i>=len(row):continue
                    c=row[i];w=c//64;bit=np.uint64(1)<<np.uint64(c%64)
                    size=0;single=-1
                    for h in range(83):
                        if forward[t,h,w]&suffix[h,w]&bit:
                            size+=1;single=h
                            if size==2:break
                    if size==0:return False
                    if size==1:
                        tag=1 if before==0 else -1
                        if tags[single]==-tag:return False
                        tags[single]=tag
                if t:
                    u=np.zeros(2,np.uint64)
                    for h in range(83):
                        if block[h]:u|=suffix[base[h]]
                    prev=np.empty_like(suffix)
                    for h in range(83):
                        prev[h]=u if block[h] else suffix[base[h]]
                    suffix=prev
        if np.array_equal(last,tags):return True
    raise ValueError("propagation did not converge")


def pack(rows):
    return np.concatenate(rows),np.cumsum([0]+list(map(len,rows)))


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    flat,ends=pack(rows);assert len(flat)==1036
    seen=occurrences(rows);passed=[];tested=0;plants=[]
    for seed in range(START,START+COUNT):
        root,base=rows_for(seed);slots=np.argsort(root);base=np.array(base)
        for offset in np.flatnonzero(scan(slots,base,seen,16)==0):
            tested+=1
            tags=np.zeros(83,np.int8)
            if derive(slots,base,offset,flat,ends,tags):
                passed.append([seed,int(offset),tags.tolist()])
        if seed<START+4:
            rng=random.Random(seed+1652);offset=rng.randrange(83)
            group=[(offset+i)%83 for i in range(16)]
            perm=np.arange(83);perm[group]=rng.sample(group,16)
            moves=[base,base[perm]];heads=[];actions=[]
            for h in rng.sample(range(83),83):
                k=rng.randrange(2)
                if moves[k][h] in [h,*heads] or any(moves[a][j]==h for a,j in zip(actions,heads)):continue
                heads.append(h);actions.append(k)
            synthetic=[]
            for row in rows:
                deck=np.array(root);out=[]
                for _ in row:
                    j=rng.randrange(len(heads));out.append(deck[heads[j]])
                    deck=deck[np.argsort(moves[actions[j]])]
                synthetic.append(out)
            actual=np.full(83,-1,np.int8);actual[heads]=1
            tags=np.zeros_like(actual)
            assert derive(slots,base,offset,*pack(synthetic),tags)
            assert np.all((tags==0)|(tags==actual))
            assert derive(slots,base,offset,*pack(synthetic),actual.copy())
            plants.append(dict(forced=int(np.count_nonzero(tags)),key_hash=hashlib.sha256(bytes(root+base.tolist()+perm.tolist()+heads+actions)).hexdigest()))
    assert tested==3746
    files=[Path(__file__),source,HERE/'seeded_exception_block.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(tested=tested,passed=passed,plants=plants,coords='raw0 all nine full length preexposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print(tested,len(passed),len({r[0] for r in passed}),plants,flush=True)


if __name__=='__main__':
    main()
