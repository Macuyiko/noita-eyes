"""Refit fixed central trigger schedules on unaligned flanking ciphertext cells."""
from collections import Counter
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from overlap_finite_orbits import LATTICES,make,pieces,reduce,replay

HERE=Path(__file__).resolve().parent
ALL=(1<<len(LATTICES))-1
SPANS=[('E4',57,102),('W4',59,105),('E5',58,103)]


@lru_cache(None)
def zero(dx,dy):
    return sum(1<<j for j,lat in enumerate(LATTICES) if reduce((dx,dy),lat)==0)


def solve(args):
    chosen=[];total=0
    for pos,rel,neq in pieces(args):
        possible=ALL
        for dx,dy in rel:
            possible &= zero(dx,dy)
            if not possible:return 'excluded',None
        for dx,dy in neq:
            possible &= ~zero(dx,dy)
            if not possible:return 'excluded',None
        lat=LATTICES[(possible&-possible).bit_length()-1]
        total+=lat[0];chosen.append((pos,lat))
    return ('witness' if total<=83 else 'unresolved'),chosen


def central(rows,later,chosen):
    args=make(rows,[(10,0),(later,2)],True)
    for i in chosen:
        mask=args[-1]==i;args[-1][mask]=46;args[-2][mask]=1
    return args


def extend(base,extra,bits):
    raw,starts,ends,classes,tokens=base
    ct=[];ss=[];ee=[];cs=[];hs=[]
    for p,(start,stop) in enumerate(zip(starts,ends)):
        ss.append(len(ct))
        for flank in (0,1):
            if flank:
                ct.extend(raw[start:stop]);cs.extend(classes[start:stop]);hs.extend(tokens[start:stop])
            for i,(side,lr,c) in enumerate(extra):
                if (side,lr)==(p,flank):
                    ct.append(c);cs.append(bits[i]);hs.append(46 if bits[i] else 50+i)
        ee.append(len(ct));ct.append(-1);cs.append(-1);hs.append(-1)
    return tuple(np.array(x) for x in (ct,ss,ee,cs,hs))


def planted(base,key,seed):
    rng=random.Random(seed)
    raw,starts,ends,classes,tokens=base
    mapped={int(k):v for k,v in key['heads'].items()}
    extra=[];bits=[]
    for p,(start,stop) in enumerate(zip(starts,ends)):
        before=key['roots'][p].copy()
        for flank in (0,1):
            b=rng.randrange(2)
            h=mapped[46] if b else rng.choice([v for k,v in mapped.items() if k!=46])
            if not flank:c=before[key['rows'][b][h]]
            else:
                deck=before.copy()
                for t in range(start,stop):
                    nxt=deck.copy()
                    for i,j in enumerate(key['rows'][classes[t]]):nxt[j]=deck[i]
                    deck=nxt
                c=deck[h]
            extra.append((p,flank,c));bits.append(b)
    args=extend(base,extra,bits)
    status,parts=solve(args)
    assert status!='excluded'
    if status=='witness':replay(args,parts)
    return dict(seed=seed,status=status,extra=extra,bits=bits)


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data[n][a:b] for n,a,b in SPANS]
    prior=HERE/'overlap_finite_orbits.json'
    cases=json.loads(prior.read_bytes())['audit']
    extra=[(p,i,data[n][t]) for p,(n,a,b) in enumerate(SPANS) for i,t in enumerate((a-1,b))]
    out=[];controls=[];first=None
    for index,(later,chosen,_) in enumerate(cases):
        base=central(rows,later,chosen)
        status,parts=solve(base);assert status=='witness'
        key=replay(base,parts)
        controls.append(planted(base,key,1611+index))
        individual=[]
        for event in extra:
            result=[]
            for b in (0,1):
                args=extend(base,[event],[b]);status,parts=solve(args)
                if status=='witness':replay(args,parts)
                result.append(status)
            individual.append(result)
        outcomes={}
        for bits in itertools.product(range(2),repeat=len(extra)):
            code=''.join(map(str,bits))
            if any(individual[i][b]=='excluded' for i,b in enumerate(bits)):
                outcomes[code]='excluded';continue
            args=extend(base,extra,bits);status,parts=solve(args)
            if status=='witness':
                key=replay(args,parts)
                if first is None:first=dict(later=later,chosen=chosen,bits=bits,key=key)
            outcomes[code]=status
        out.append(dict(later=later,chosen=chosen,individual=individual,outcomes=outcomes))
    print('joint',Counter(s for r in out for s in r['outcomes'].values()),'schedules',Counter('witness' if 'witness' in r['outcomes'].values() else 'unresolved' if 'unresolved' in r['outcomes'].values() else 'excluded' for r in out))
    print('individual',[[sum(r['individual'][i][b]=='witness' for r in out) for b in (0,1)] for i in range(6)])
    paths=(source,prior,Path(__file__),HERE/'overlap_finite_orbits.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(extra=extra,results=out,controls=controls,first=first,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
