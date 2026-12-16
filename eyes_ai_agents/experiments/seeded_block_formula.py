"""Single-seed decks with all sixteen cyclic cuts and compact fixed per-head formulas."""
import hashlib
from itertools import product
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


def rules():
    programs={}
    h=np.arange(83,dtype=np.int64)
    for a,b in product(range(16),repeat=2):
        programs.setdefault(bytes(((a*h+b)%16).astype(np.uint8)),['affine',a,b])
    for q in (1,2,3):
        for values in product(range(16),repeat=q):
            programs.setdefault(bytes(np.array(values,dtype=np.uint8)[h%q]),['period',*values])
    return np.array([list(x) for x in programs],np.uint8),list(programs.values())


def geometry(seed,off):
    root,base=map(np.array,rows_for(seed))
    block=(off+np.arange(16))%83
    moves=np.tile(base,(16,1))
    for k in range(16):moves[k,block]=base[np.roll(block,-k)]
    return root,moves


def timeline(rows):
    return np.array([(i,c[t]) for t in range(max(map(len,rows))) for i,c in enumerate(rows) if t<len(c)])


@njit
def filter_rules(start,moves,known,ticks,programs):
    passed=np.zeros(len(programs),np.bool_)
    # Outside the exception block every cut agrees; direct tag conflicts
    # were already screened. The inner prefilter only needs nonconstant heads.
    constrained=np.array([h for h in range(83) if known[h]==1 and moves[0,h]!=moves[1,h]],dtype=np.int64)
    scratch=np.empty((9,83),np.int64)
    for r in range(len(programs)):
        table=programs[r];valid=True
        for h in constrained:
            if known[moves[table[h],h]]==1:
                valid=False;break
        if not valid:continue
        tags=known.copy()
        for p in range(9):scratch[p]=start
        for panel,c in ticks:
            h=scratch[panel,c];k=table[h];after=moves[k,h]
            if tags[h]==-1 or tags[after]==1 or h==after:
                valid=False;break
            tags[h]=1;tags[after]=-1
            for card in range(83):scratch[panel,card]=moves[k,scratch[panel,card]]
        passed[r]=valid
    return np.flatnonzero(passed)


def decrypt(row,root,moves,table):
    deck=root.tolist();heads=[]
    for c in row:
        h=deck.index(c);heads.append(h)
        deck=[deck[j] for j in np.argsort(moves[table[h]])]
    return heads


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    ticks=timeline(rows);programs,labels=rules()
    prior=HERE/'seeded_block_returns.json';survivors=json.loads(prior.read_bytes())['passed']
    controls=[]
    for j,key in enumerate((['affine',3,5],['affine',8,3],['period',2,3],['period',5,9,13])):
        seed,off,_=survivors[j*700];root,moves=geometry(seed,off);idx=labels.index(key)
        table=programs[idx];rng=random.Random(1656+j);heads=[];reserve=set()
        for h in rng.sample(range(83),83):
            dest=moves[table[h],h]
            if h!=dest and h not in reserve and dest not in heads:
                heads.append(h);reserve.add(dest)
        lookup=rng.choices(heads,k=83);plant=[]
        for row in rows:
            deck=root.copy();out=[]
            for c in row:
                h=lookup[c];out.append(int(deck[h]));deck=deck[np.argsort(moves[table[h]])]
            plant.append(out)
        fit=filter_rules(np.argsort(root),moves,np.zeros(83,np.int8),timeline(plant[:-1]),programs)
        assert idx in fit
        pt=[lookup[c] for c in rows[-1]]
        controls.append(dict(seed=seed,offset=off,rule=key,fit=[labels[v] for v in fit],
            predicted=sum(decrypt(plant[-1],root,moves,programs[v])==pt for v in fit),
            key_hash=hashlib.sha256(bytes(root.tolist()+table.tolist()+heads+lookup)).hexdigest()))
    found=[]
    for seed,off,known in survivors:
        root,moves=geometry(seed,off)
        fit=filter_rules(np.argsort(root),moves,np.array(known,np.int8),ticks,programs)
        if len(fit):found.append([seed,off,[labels[v] for v in fit]])
    paths=[source,prior,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(programs=len(programs),pairs=len(survivors),found=found,
        controls=controls,coords='raw0 all nine shared entry, previously exposed target; plants ninth panel withheld',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
    print(len(programs),len(found),[(len(x['fit']),x['predicted']) for x in controls])


if __name__=='__main__':
    main()
