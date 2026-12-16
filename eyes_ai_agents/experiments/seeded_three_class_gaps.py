"""Free reserve holes in a cyclic strided three-group layout, exact by occupied-head counts."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit,prange,set_num_threads
from seeded_three_class_stride import START,setup,geometry,pack

HERE=Path(__file__).resolve().parent


def options():
    coords=np.array([[(pow(s,-1,83)*(h-a))%83 for h in range(83)] for s in range(1,83) for a in range(83)],np.uint8)
    widths=[]
    for a in range(10,64):
        for b in range(10,64):
            w=(a,b,83-a-b)
            mask=sum(1<<d for d in range(3) if all(x>=(10 if i==d else 25) for i,x in enumerate(w)))
            if mask:widths.append((a,a+b,mask))
    return coords,np.array(widths,np.int64)


def histories(moves):
    bank=np.empty((364,83),np.uint8);bank[0]=np.arange(83)
    for i in range(121):
        for k in range(3):bank[3*i+1+k]=moves[k,bank[i]]
    return bank


@njit
def fits(ct,lengths,roots,bank,q,a,end,mask):
    occupied=np.zeros(83,np.uint8);counts=np.zeros(3,np.int64)
    for p in range(len(lengths)):
        slots=roots[p].copy();word=0
        for t in range(lengths[p]):
            h=bank[word,slots[ct[p,t]]];v=q[h]
            k=0 if v<a else (1 if v<end else 2)
            if not occupied[h]:
                occupied[h]=1;counts[k]+=1
                if counts[k]>25:return 0
                if counts[k]==11:
                    mask &= ~(1<<k)
                    if mask==0:return 0
            word=3*word+1+k
            if word>=121:
                for c in range(83):slots[c]=bank[word,slots[c]]
                word=0
    return mask


@njit(parallel=True)
def scan(ct,lengths,roots,bank,coords,widths):
    passed=np.zeros((len(coords),len(widths)),np.uint8)
    for i in prange(len(coords)):
        for j in range(len(widths)):
            a,end,mask=widths[j]
            passed[i,j]=fits(ct,lengths,roots,bank,coords[i],a,end,mask)
    return passed


def gaps_oracle():
    rng=random.Random(1662)
    for _ in range(200):
        widths=[rng.randrange(1,5) for _ in range(3)]
        ranges=np.split(np.arange(sum(widths)),np.cumsum(widths)[:-1])
        used={h for h in range(sum(widths)) if rng.randrange(3)==0}
        for d in range(3):
            cap=[1 if k==d else 2 for k in range(3)]
            predicted=all(len(used&set(bank))<=need<=len(bank) for bank,need in zip(ranges,cap))
            brute=any(used<=set(H) and [len(set(H)&set(bank)) for bank in ranges]==cap for H in combinations(range(sum(widths)),5))
            assert predicted==brute


def decoded(row,root,mv,chart):
    deck=root.tolist();out=[]
    for c in row:
        h=deck.index(int(c));out.append(h);deck=[deck[x] for x in np.argsort(mv[chart[h]])]
    return out


def chart(q,w):
    return np.where(q<w[0],0,np.where(q<w[1],1,2))


def main():
    set_num_threads(8);gaps_oracle()
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    q,widths=options();actual=pack(rows);rng=random.Random(1662);found=[];controls=[]
    for i in range(2):
        seed=START+i;mode=i;mv,root=geometry(setup(seed),mode)
        qi=rng.randrange(len(q));wi=rng.randrange(len(widths));w=widths[wi]
        tags=chart(q[qi],w);digit=next(d for d in range(3) if w[2]&(1<<d))
        heads=sum([rng.sample(np.flatnonzero(tags==k).tolist(),10 if digit==k else 25) for k in range(3)],[])
        lookup=[[rng.choice(heads) for _ in range(83)] for _ in range(max(map(len,rows)))]
        synthetic=[];truth=[]
        for p,row in enumerate(rows):
            deck=root[p].copy();ct=[];pt=[]
            for t,c in enumerate(row):
                h=lookup[t][c];ct.append(int(deck[h]));pt.append(h);deck=deck[np.argsort(mv[tags[h]])]
            synthetic.append(ct);truth.append(pt)
        # Blind chart search over the planted stride's 83 starts, both deal modes, four seeds.
        start=83*(qi//83);hits=[]
        for ss in range(START,START+4):
            for mm in range(2):
                m,r=geometry(setup(ss),mm)
                v=scan(*pack(synthetic[:-1]),np.argsort(r,axis=1).astype(np.uint8),histories(m),q[start:start+83],widths)
                for x,y in np.argwhere(v):
                    seq=decoded(synthetic[-1],r[-1],m,chart(q[start+x],widths[y]))
                    hits.append([ss,mm,int(start+x),int(y),seq==truth[-1]])
        assert [seed,mode,qi,wi,True] in hits
        controls.append(dict(hits=hits,key_hash=hashlib.sha256(bytes(root.flatten().tolist()+mv.flatten().tolist()+tags.tolist()+heads)).hexdigest()))
    for seed in range(START,START+4):
        for mode in range(2):
            mv,root=geometry(setup(seed),mode)
            passed=scan(*actual,np.argsort(root,axis=1).astype(np.uint8),histories(mv),q,widths)
            found.extend([seed,mode,int(i),int(j),int(passed[i,j])] for i,j in np.argwhere(passed))
            print(seed,mode,len(found),flush=True)
    paths=[source,Path(__file__),HERE/'seeded_three_class_stride.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(widths=len(widths),coordinates=len(q),configs=8*len(q)*len(widths),
        found=found,controls=controls,coords='raw0 all nine shared or successive roots in corpus order; preexposed target, synthetic E5 held out, control stride supplied',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))


if __name__=='__main__':main()
