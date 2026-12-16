"""Global fixed-orbit projection for a crib, with exact balanced two-bank disagreement count."""
import ast
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent


def components(pt,ct):
    parts=[]
    for a,c in zip(pt,ct):
        s={('letter',a),('card',int(c))}
        for g in parts.copy():
            if s&g:s|=g;parts.remove(g)
        parts.append(s)
    return [dict(letters=sorted(v for t,v in g if t=='letter'),cards=sorted(v for t,v in g if t=='card')) for g in parts]


@njit
def optimize(matrix,k,mobile=False):
    # Assign all letters initially to bank B. Marginal gain from assigning
    # a ciphertext label to A is countA-countB for that label. Take top k.
    m,n=matrix.shape
    totals=matrix.sum(axis=0)
    weights=-totals.copy()
    maxw=totals.max()
    hist=np.zeros(2*maxw+1,np.int64)
    for v in weights:hist[maxw+v]+=1
    nz=np.full((m,n),-1,np.int64)
    for a in range(m):
        vals=np.where(matrix[a]>0)[0];nz[a,:len(vals)]=vals
    pure_a=0;pure_b=np.count_nonzero(totals);mixed=0
    letter_count=0;total_a=0
    best=matrix.sum()+1;ways=0;bestmask=0
    for i in range(1<<m):
        mask=i^(i>>1)
        if i:
            a=0
            digit=i&-i
            while digit>1:a+=1;digit>>=1
            step=1 if (mask>>a)&1 else -1
            letter_count+=step
            for c in nz[a]:
                if c<0:break
                delta=step*matrix[a,c]
                total_a+=delta
                if weights[c]==totals[c]:pure_a-=1
                elif weights[c]==-totals[c]:pure_b-=1
                else:mixed-=1
                hist[maxw+weights[c]]-=1
                weights[c]+=2*delta
                hist[maxw+weights[c]]+=1
                if weights[c]==totals[c]:pure_a+=1
                elif weights[c]==-totals[c]:pure_b+=1
                else:mixed+=1
        # Each plaintext character requires a distinct read position.
        if letter_count>k or m-letter_count>n-k:continue
        remaining=k;miss=total_a
        for g in range(2*maxw,-1,-1):
            take=min(remaining,hist[g])
            miss-=(g-maxw)*take
            remaining-=take
            if remaining==0:break
        if mobile:
            # At the two extremes a label was requested by just one bank;
            # every other observed label must have changed bank at least once.
            miss=mixed+max(0,pure_a-k)+max(0,pure_b-(n-k))
        if miss<best:best=miss;bestmask=mask;ways=0
        if miss==best:ways+=1
    return best,bestmask,ways


def compute(pt,ct,n,k,mobile=False):
    abc=sorted(set(pt),key=lambda c:(pt.count(c),c))
    matrix=np.zeros((len(abc),n),dtype=np.int64)
    for a,c in zip(pt,ct):matrix[abc.index(a),c]+=1
    cost,mask,count=optimize(matrix,k,mobile)
    bank={a for j,a in enumerate(abc) if mask>>j&1}
    if mobile:
        sides={c:{a in bank for a,z in zip(pt,ct) if z==c} for c in set(ct)}
        pure_a=sorted(c for c,v in sides.items() if v=={True})
        pure_b=sorted(c for c,v in sides.items() if v=={False})
        must_change=sorted([c for c,v in sides.items() if len(v)==2]+pure_a[k:]+pure_b[n-k:])
        assert len(must_change)==cost
        return dict(lower_bound=cost,letter_partitions=count,letters=sorted(bank),relaxed_mobile=must_change)
    gain=Counter()
    for a,c in zip(pt,ct):gain[c]+=1 if a in bank else -1
    chosen=sorted(range(n),key=lambda c:(-gain[c],c))[:k]
    misses=[t for t,(a,c) in enumerate(zip(pt,ct)) if (a in bank)!=(c in chosen)]
    assert len(misses)==cost
    return dict(errors=cost,letter_partitions=count,letters=sorted(bank),labels=chosen,exceptions=misses)


def main():
    source=HERE.parent/'data/corpus.json';qsrc=HERE/'naugam_transcribing_scan.py'
    q=next(ast.literal_eval(n.value) for n in ast.parse(qsrc.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='QUOTE')
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];text=q.replace('\n',' ')[41:41+len(row)]
    rng=random.Random(1624);controls=[]
    for _ in range(40):
        pt='abcd'+''.join(rng.choices('abcd',k=14));ct=rng.choices(range(7),k=len(pt));k=rng.randrange(1,7)
        brute=min(sum((a in letters)!=(c in cards) for a,c in zip(pt,ct))
                  for size in range(max(0,4-7+k),min(k,4)+1) for letters in combinations('abcd',size) for cards in combinations(range(7),k))
        assert compute(pt,ct,7,k)['errors']==brute
        cards=set(ct)
        # Enumerate marked mobile labels; fixed labels need consistent roles
        # and a distinct slot on their side, mobile labels are unrestricted.
        freebest=min(len({c for a,c in zip(pt,ct) if (a in letters)!=(c in slots)})
                     for size in range(max(0,4-7+k),min(k,4)+1) for letters in combinations('abcd',size) for slots in combinations(range(7),k))
        assert compute(pt,ct,7,k,True)['lower_bound']==freebest
    # A physical fixed-head orbit-preserving cipher using the exact same text.
    root=rng.sample(range(83),83);deck=root.copy();abc=sorted(set(text))
    heads=dict(zip(abc,rng.sample(range(83),len(abc))))
    moves={a:rng.sample(range(41),41)+rng.sample(range(41,83),42) for a in abc}
    synth=[]
    for c in text:
        synth.append(deck[heads[c]])
        deck=[deck[i] for i in moves[c]]
    assert compute(text,synth,83,41)['errors']==0
    out=[]
    for shift in (0,1,7,17,34,51,68,85,119):
        stream=row[shift:]+row[:shift]
        groups=components(text,stream)
        out.append(dict(shift=shift,largest=max(len(g['cards']) for g in groups),groups=groups,fit=compute(text,stream,83,41),mobile=compute(text,stream,83,41,True)))
    print([(r['shift'],r['largest'],r['fit']['errors'],r['mobile']['lower_bound']) for r in out])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,source_offset=41,raw=[0,len(row)],plant_hash=hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,qsrc,Path(__file__))})))

if __name__=='__main__':main()

