"""Maximize readable slots on the outside-block paths subject to two arbitrary guarded rows."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from seeded_block_returns import derive, pack, rows_for

HERE=Path(__file__).resolve().parent


def maximize(base,block,tags):
    # Removing the block's outgoing edges leaves paths from exits to block slots.
    # Each selected end costs 1 and each selected start costs 2, total <=2*|block|.
    block=set(block);limit=2*len(block)
    seen=set();total={0:(0,0)}
    for entry in sorted(block):
        h=base[entry];path=[]
        while True:
            assert h not in seen
            seen.add(h);path.append(h)
            if h in block:break
            h=base[h]
        states={(0,0):(0,0)}
        for j,h in enumerate(path):
            nxt={}
            for (prev,cost),(size,mask) in states.items():
                for x in (0,1):
                    if (prev and x) or tags[h]==(1 if not x else -1):continue
                    charge=x*(2*(j==0)+(j==len(path)-1))
                    key=(x,cost+charge)
                    val=(size+x,mask|(x<<h))
                    if key not in nxt or val[0]>nxt[key][0]:nxt[key]=val
            states=nxt
        merged={}
        for (_,a),(k,m) in states.items():
            for b,(other,mask) in total.items():
                key=a+b;count=k+other
                if key<=limit and (key not in merged or count>merged[key][0]):
                    merged[key]=(count,mask|m)
        total=merged
    assert len(seen)==len(base)
    return max(total.values(),default=(-1,0))


def construct(base,block,heads):
    selected=sorted(set(block)&heads);exits=[h for h in block if base[h] not in heads]
    assert len(selected)<=2*len(exits)
    group={h:int(i>=len(exits)) for i,h in enumerate(selected)}
    moves=[]
    for k in range(2):
        assigned=dict(zip([h for h in selected if group[h]==k],exits))
        rest=iter(sorted(set(block)-set(assigned.values())))
        move=base.copy()
        for h in block:move[h]=base[assigned[h] if h in assigned else next(rest)]
        assert sorted(move)==list(range(len(base)))
        moves.append(move)
    assert all(moves[group.get(h,0)][h] not in heads for h in heads)
    return moves,group


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    flat,ends=pack(rows);assert len(flat)==1036
    rng=random.Random(1658)
    for _ in range(200):
        n=rng.randrange(3,10);p=rng.sample(range(n),n);base=[0]*n
        for a,b in zip(p,p[1:]+p[:1]):base[a]=b
        block=set(rng.sample(p,rng.randint(1,n)))
        tags=rng.choices([-1,0,1],weights=[1,4,1],k=n)
        best=-1
        for mask in range(1<<n):
            H={i for i in p if (mask>>i)&1}
            if any((tags[i]==1 and i not in H) or (tags[i]==-1 and i in H) for i in p):continue
            if any(base[h] in H for h in H-block):continue
            if len(H&block)>2*sum(base[h] not in H for h in block):continue
            best=max(best,len(H))
        assert maximize(base,block,tags)[0]==best
    prior=HERE/'seeded_block_returns.json';cases=json.loads(prior.read_bytes())['passed']
    counts=Counter();viable=Counter();records=[]
    for seed,off,tags in cases:
        root,base=rows_for(seed);block=[(off+j)%83 for j in range(16)]
        size,mask=maximize(base,block,tags)
        H={h for h in range(83) if (mask>>h)&1}
        assert len(H)==size and size<=45
        moves,group=construct(base,block,H)
        fixed=np.full(83,-1,np.int8);fixed[list(H)]=1
        passes=bool(derive(np.argsort(root),np.array(base),off,flat,ends,fixed))
        counts[size]+=1
        if passes:viable[size]+=1
        records.append([seed,off,size,sorted(H),passes])
    files=[source,prior,Path(__file__),HERE/'seeded_block_returns.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,maxima=counts,passing=viable,
        coords='full raw0 nine panels previously exposed; maximum under forced tags and static guard; path check allows independent free routing',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print(sorted(counts.items()),sorted(viable.items()))


if __name__=='__main__':main()
