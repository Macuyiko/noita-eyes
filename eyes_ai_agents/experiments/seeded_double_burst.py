"""Exhaust paired bursts around a common word, tracking the shared labels of both islands."""
from itertools import product,permutations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from seeded_three_class_stride import START,setup

HERE=Path(__file__).resolve().parent


def words(moves,depth):
    result=[]
    for word in product(range(len(moves)),repeat=depth):
        pos=np.arange(moves.shape[1])
        for k in word:pos=moves[k,pos]
        result.append(pos)
    return np.array(result)


@njit
def evaluate(w,first_need,last_need,overlap):
    n=len(w[0]);l=len(w);fixed=np.zeros((l,l,n),np.bool_)
    sizes=np.zeros((l,l),np.int64)
    both=first_need+last_need-overlap
    examples=np.full((3,5),-1,np.int64);counts=np.zeros(3,np.int64)
    best=0;fronts=0
    for a in range(l):
        for b in range(l):
            for x in range(n):
                fixed[a,b,x]=(w[a,x]==w[b,x])
                sizes[a,b]+=fixed[a,b,x]
    for a in range(l):
        for b in range(a+1,l):
            # One divergent burst only. All positions are fixed on the other island
            # if only the second diverges; with only the first divergent, I=F.
            if sizes[a,b]>=last_need and n>=both:
                counts[0]+=1;examples[0]=np.array([0,0,0,a,b])
            if sizes[a,b]>=both:
                counts[1]+=1;examples[1]=np.array([a,b,0,0,0])
            if sizes[a,b]<first_need:continue
            sources=np.flatnonzero(fixed[a,b]);fronts+=1
            for mid in range(l):
                left=w[mid,w[a]];right=w[mid,w[b]];common=left[sources]
                for c in range(l):
                    for d in range(l):
                        if c==d or sizes[c,d]<overlap:continue
                        kept=0
                        for z in common:kept+=fixed[c,d,z]
                        if kept<overlap:continue
                        final=0
                        for x in range(n):final+=w[c,left[x]]==w[d,right[x]]
                        best=max(best,final)
                        if final>=last_need and sizes[a,b]+final-kept>=both:
                            counts[2]+=1;examples[2]=np.array([a,b,mid,c,d])
    return counts,examples,best,fronts


def oracle():
    rng=random.Random(1665);hits=0
    for _ in range(12):
        n=6;mv=np.array([rng.sample(range(n),n) for k in range(2)])
        w=words(mv,2);actual=evaluate(w,2,3,1)[0][2]
        brute=0
        # Independently place four distinct labels in the entry deck.
        placements=list(permutations(range(n),4))
        for a,b,mid,c,d in product(range(4),repeat=5):
            if a>=b or c==d:continue
            left=w[c][w[mid][w[a]]];right=w[d][w[mid][w[b]]]
            I=w[a]==w[b];F=left==right
            brute+=any(I[i] and I[j] and F[j] and F[k] and F[m] for i,j,k,m in placements)
        assert brute==actual
        hits+=brute
    assert hits
    return hits


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    e,w=data['E1'],data['W1'];early=set(e[29:33]);late=set(e[37:50])
    assert e[29:33]==w[29:33] and e[37:50]==w[37:50] and early&late=={19,21}
    records=[]
    for seed in range(START,START+16):
        moves=setup(seed)[1:4];table=words(moves,4)
        counts,examples,best,fronts=evaluate(table,len(early),len(late),len(early&late))
        records.append(dict(seed=seed,single_second_orbits=int(counts[0]),single_first_orbits=int(counts[1]),dual_word_orbits=int(counts[2]),
            max_final_with_overlap=int(best),first_word_pairs=int(fronts),examples=examples.tolist(),rows_hash=hashlib.sha256(moves.tobytes()).hexdigest()))
    test=oracle();files=[source,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,tiny_valid=test,coords='raw0 header inclusive. E1/W1 shared entry raw25, common inputs raw29:33 and raw37:50; exposed target, unordered first differing word pair',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print([(r['seed'],r['dual_word_orbits'],r['max_final_with_overlap']) for r in records])
    print('single',sum(x['single_first_orbits']+x['single_second_orbits'] for x in records))


if __name__=='__main__':main()
