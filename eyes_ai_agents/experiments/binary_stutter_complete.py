"""Binary class tapes for the E1/W1 stutter; distinguish true state resync from partial reads."""
from pathlib import Path
from itertools import product
import json
import hashlib
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


def words(rows):
    out=[]
    for bits in product(range(2),repeat=4):
        p=np.arange(len(rows[0]))
        for b in bits:p=rows[b][p]
        out.append(p)
    return np.array(out)


@njit
def count(perms,a,b,overlap):
    n=perms.shape[1]
    result=np.zeros((2,2,2),np.int64)
    example=np.full((2,2,2,5),-1,np.int64)
    for i in range(16):
        for j in range(16):
            first=perms[i]==perms[j]
            nfirst=first.sum()
            if nfirst<a:continue
            for middle in range(16):
                u=perms[middle][perms[i]]
                v=perms[middle][perms[j]]
                for k in range(16):
                    end1=perms[k][u]
                    for l in range(16):
                        last=perms[l][v]==end1
                        nlast=last.sum()
                        both=(first&last).sum()
                        if nlast<b or both<overlap or nfirst+nlast-both<a+b-overlap:continue
                        ix=(int(i!=j),int(k!=l),int(nlast==n))
                        result[ix]+=1
                        example[ix]=np.array([i,j,middle,k,l])
    return result,example


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    e,w=full['E1'],full['W1']
    assert e[29:33]==w[29:33] and e[37:50]==w[37:50]
    x,y=set(e[29:33]),set(e[37:50])
    sizes=len(x),len(y),len(x&y)
    records=[]
    for seed in range(1602763853,1602763869):
        seed_rows=rows_for(seed)
        common_header=len(set(e[1:25]))
        assert e[1:25]==w[1:25]
        header_agreement=sum(a==b for a,b in zip(*seed_rows))
        perms=words(np.array(seed_rows))
        result,examples=count(perms,*sizes)
        records.append(dict(seed=seed,header_agreement=header_agreement,counts=result.tolist(),examples=examples.tolist()))
    matched=[]
    for seed in range(1602763853,1602763869):
        base,order=rows_for(seed)
        for swaps in (1,2,4,8,16,32,40,41):
            other=base.copy()
            for a,b in zip(order[:2*swaps:2],order[1:2*swaps:2]):other[a],other[b]=other[b],other[a]
            counts,_=count(words(np.array([base,other])),*sizes)
            matched.append(dict(seed=seed,swaps=swaps,counts=counts.tolist()))
    # Nearby rows guarantee agreement away from a small moved set. Generate
    # actual shared reads on both islands after two different four-step words.
    rng=random.Random(1618)
    base=rng.sample(range(83),83)
    other=base.copy()
    other[0],other[1]=other[1],other[0]
    row=np.array([base,other])
    perms=words(row)
    i,j,m,k,l=0,1,7,0,1
    u,v=perms[i],perms[j]
    end1,end2=perms[k][perms[m][u]],perms[l][perms[m][v]]
    first=set(np.where(u==v)[0]);second=set(np.where(end1==end2)[0])
    common=sorted(first&second)[:sizes[2]]
    aa=set(common+sorted(first-set(common))[:sizes[0]-sizes[2]])
    bb=set(common+sorted(second-aa)[:sizes[1]-sizes[2]])
    assert (len(aa),len(bb),len(aa&bb))==sizes
    # Explicitly read those labels, in the observed repeat pattern, on both
    # decks; each island uses the same head and class bit in both panels.
    mapping=dict(zip(sorted(x&y),common))
    mapping.update(zip(sorted(x-y),sorted(aa-set(common))))
    mapping.update(zip(sorted(y-x),sorted(bb-set(common))))
    p,q=u.copy(),v.copy()
    for t,c in enumerate(e[29:33]):
        z=mapping[c]
        assert p[z]==q[z]
        bit=(m>>(3-t))&1
        p,q=row[bit][p],row[bit][q]
    p,q=perms[k][p],perms[l][q]
    for c in e[37:50]:
        z=mapping[c]
        assert p[z]==q[z]
        p,q=row[0][p],row[0][q]
    result,_=count(perms,*sizes)
    assert result[1,1,int(np.array_equal(end1,end2))]>0
    print(sizes,[(r['seed'],int(np.sum(r['counts']))-4096) for r in records])
    # Independent physical fixture: twelve fixed heads plus an active tail.
    base=list(range(12))+list(range(13,83))+[12]
    alt=base.copy()
    alt[18],alt[19]=alt[19],alt[18]
    actions=[base,alt]
    lookup={c:i for i,c in enumerate(sorted(x|y))}
    outputs=[]
    for panel in range(2):
        text=[14+panel]*4+[lookup[c] for c in e[29:33]]+[14+panel]*4+[lookup[c] for c in e[37:50]]
        deck=list(range(83));trace=[]
        for h in text:
            trace.append(deck[h])
            nd=deck.copy()
            for u,v in enumerate(actions[h%2]):nd[v]=deck[u]
            deck=nd
        outputs.append(trace)
    assert outputs[0][4:8]==outputs[1][4:8] and outputs[0][12:]==outputs[1][12:]
    assert all(outputs[0][t]!=outputs[1][t] for t in (0,1,2,3,8,9,10,11))
    physcounts,_=count(words(np.array(actions)),*sizes)
    assert physcounts[1,1].sum()>0
    files=[source,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,matched=matched,physical_fixture=dict(rows=actions,traces=outputs),opening_distinct=common_header,sizes=sizes,coordinates='raw0 inclusive; E1/W1 [25:29),[29:33),[33:37),[37:50)',control=dict(rows=row.tolist(),words=[i,j,m,k,l],labels={int(c):int(z) for c,z in mapping.items()},counts=result.tolist()),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()


