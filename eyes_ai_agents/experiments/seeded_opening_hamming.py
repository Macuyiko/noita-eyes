"""Bound opening input disagreements under arbitrary global head-to-row classes."""
from itertools import product,combinations
from pathlib import Path
import hashlib
import json
import random
from collections import Counter

import numpy as np
from numba import njit
from seeded_three_class_stride import START,setup,geometry

HERE=Path(__file__).resolve().parent


@njit
def follow(left,right,tags,moves,budget):
    # With equal future input, the same moves preserve equality of every paired
    # position. If all positions already match, every completion works.
    if np.array_equal(left,right):return True
    if budget==0:return False
    a=left[0];b=right[0];delta=int(a!=b)
    for k in range(len(moves)):
        if tags[a]>=0 and tags[a]!=k:continue
        for j in range(len(moves)):
            if (a==b and j!=k) or (tags[b]>=0 and tags[b]!=j):continue
            updated=tags.copy();updated[a]=k;updated[b]=j
            if follow(moves[k,left[1:]],moves[j,right[1:]],updated,moves,budget-delta):
                tags[:]=updated
                return True
    return False


def check(ra,rb,moves,deck_a,deck_b,header_a,header_b,limit):
    sa=np.argsort(deck_a)[ra];sb=np.argsort(deck_b)[rb]
    if sa[0]==sb[0] and header_a!=header_b:return None
    tags=np.full(len(deck_a),-1,np.int8)
    tags[sa[0]]=header_a;tags[sb[0]]=header_b
    if not follow(moves[header_a,sa[1:]],moves[header_b,sb[1:]],tags,moves,limit):return None
    tags[tags<0]=0
    def replay(row,root):
        deck=root.copy();out=[]
        for c in row:
            h=int(np.flatnonzero(deck==c)[0]);out.append(h)
            deck=deck[np.argsort(moves[tags[h]])]
        return out
    a=replay(ra,deck_a);b=replay(rb,deck_b)
    assert sum(x!=y for x,y in zip(a[1:],b[1:]))<=limit
    return dict(tags=tags.tolist(),left=a,right=b)


def tiny():
    rng=random.Random(1663);counts=[0,0]
    for _ in range(120):
        n=5;mv=np.array([rng.sample(range(n),n) for k in range(2)])
        roots=[np.array(rng.sample(range(n),n)) for i in range(2)]
        rows=[[rng.randrange(n) for t in range(6)] for i in range(2)]
        first=[rng.randrange(2) for i in range(2)];limit=rng.randrange(4)
        possible=False
        for table in product(range(2),repeat=n):
            seq=[]
            for row,root in zip(rows,roots):
                deck=root.copy();word=[]
                for c in row:
                    h=deck.tolist().index(c);word.append(h);deck=deck[np.argsort(mv[table[h]])]
                seq.append(word)
            if [table[s[0]] for s in seq]==first and sum(a!=b for a,b in zip(seq[0][1:],seq[1][1:]))<=limit:
                possible=True;break
        assert possible==(check(*rows,mv,*roots,*first,limit) is not None)
        counts[int(possible)]+=1
    return counts


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    names=list(data);counts=tiny();out=[];exceptions=[];horizons=Counter()
    for seed in range(START,START+64):
        for mode in range(2):
            mv,roots=geometry(setup(seed),mode)
            for group,stop in [(('E1','W1','E2'),25),(('E4','W4','E5'),None)]:
                for a,b in combinations(group,2):
                    end=next((t for t,(x,y) in enumerate(zip(data[a][1:],data[b][1:]),1) if x!=y),min(len(data[a]),len(data[b])))
                    if stop is not None:end=min(stop,end)
                    assert data[a][1:end]==data[b][1:end]
                    for ka,kb in product(range(3),repeat=2):
                        if mode==0 and ka==kb:continue
                        key=[seed,mode,a,b,end,ka,kb]
                        witness=check(data[a][:end],data[b][:end],mv,roots[names.index(a)],roots[names.index(b)],ka,kb,3)
                        if witness:exceptions.append(dict(case=key,witness=witness))
                        horizon=None
                        if witness is None:
                            lo=0;hi=end-1
                            while lo<hi:
                                mid=(lo+hi)//2
                                viable=check(data[a][:mid+1],data[b][:mid+1],mv,roots[names.index(a)],roots[names.index(b)],ka,kb,3)
                                if viable is None:hi=mid
                                else:lo=mid+1
                            horizon=lo;horizons[lo]+=1
                        out.append(key+[bool(witness),horizon])
    paths=[source,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,exceptions=exceptions,tiny=counts,horizons=horizons,
       coordinates='body raw[1,end), header raw0, full corpus preexposed; no alphabet cap or ciphertext-derived PT ties elsewhere',
       hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),separators=(',',':')))
    print(len(out),counts,len(exceptions),sorted({(r[2],r[3],r[4]) for r in out}))
    print(sorted(horizons.items()))


if __name__=='__main__':main()
