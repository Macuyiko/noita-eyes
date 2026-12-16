"""Alphabet-only exact rejection for a deterministic cut cipher; no guard or head layout supplied."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from numba import njit
from seeded_block_formula import geometry, rules, decrypt

HERE=Path(__file__).resolve().parent
START=1602763853


def frames(base,off,length):
    power=np.arange(83);block=(off+np.arange(16))%83
    positions=[];blocks=[]
    for _ in range(length):
        positions.append(power);blocks.append(np.argsort(power)[block]);power=base[power]
    return np.array(positions,dtype=np.uint8),np.array(blocks,dtype=np.uint8)


@njit
def scan(rows,ends,root,slots,pos,block,programs,limit,minimize=False):
    kept=[]
    for r in range(len(programs)):
        table=programs[r];seen=np.zeros(83,np.uint8);count=0
        for p in range(len(ends)-1):
            # In the moving frame only 16 coordinates change at a cut.
            cards=root.copy();where=slots.copy();buf=np.empty(16,np.uint8)
            for t in range(ends[p+1]-ends[p]):
                c=rows[ends[p]+t];h=pos[t,where[c]]
                if not seen[h]:
                    seen[h]=1;count+=1
                    if count>limit:break
                k=table[h]
                if k:
                    b=block[t]
                    for i in range(16):buf[i]=cards[b[i]]
                    for i in range(16):
                        new=b[(i+k)%16];cards[new]=buf[i];where[buf[i]]=new
            if count>limit:break
        if count<=limit:
            if minimize and count<limit:
                limit=count
                kept.clear()
            kept.append(r)
    return kept


def pack(rows):
    return np.concatenate(rows).astype(np.uint8),np.cumsum([0]+list(map(len,rows)))


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    rows=list(data.values());assert sum(map(len,rows))==1036
    programs,labels=rules();flat,ends=pack(rows);results=[];controls=[]
    rng=random.Random(1660)
    for i,rule in enumerate((['affine',3,5],['affine',8,3],['period',2,3],['period',5,9,13])):
        seed=START+i;off=rng.randrange(83);root,moves=geometry(seed,off)
        pos,block=frames(moves[0],off,max(map(len,rows)))
        idx=labels.index(rule)
        heads=rng.sample(range(83),60)
        # Uniform input forces broad coverage, with shared ciphertext-template prefixes
        # preserved on first visits by copying a per-column randomized input map.
        lookup=[[rng.choice(heads) for _ in range(83)] for _ in range(len(pos))]
        synthetic=[];true=[]
        for row in rows:
            deck=root.copy();ct=[];pt=[]
            for t,c in enumerate(row):
                h=lookup[t][c];ct.append(int(deck[h]));pt.append(h)
                deck=deck[np.argsort(moves[programs[idx,h]])]
            synthetic.append(ct);true.append(pt)
        hits=scan(*pack(synthetic[:-1]),root.astype(np.uint8),np.argsort(root).astype(np.uint8),pos,block,programs,60)
        assert idx in hits
        # Direct inverses for all survivors, allowing equivalent charts.
        for j in hits:
            assert len({h for row in synthetic[:-1] for h in decrypt(row,root,moves,programs[j])})<=60
        correct=sum(decrypt(synthetic[-1],root,moves,programs[j])==true[-1] for j in hits)
        controls.append(dict(seed=seed,offset=off,rule=rule,hits=[labels[j] for j in hits],heldout_exact=correct,
             key_hash=hashlib.sha256(bytes(root.tolist()+programs[idx].tolist()+heads)).hexdigest()))
    best=83;best_keys=[]
    for seed in range(START,START+16):
        for off in range(83):
            root,moves=geometry(seed,off);pos,block=frames(moves[0],off,max(map(len,rows)))
            hits=scan(flat,ends,root.astype(np.uint8),np.argsort(root).astype(np.uint8),pos,block,programs,best,True)
            if hits:
                j=hits[0]
                size=len({h for row in rows for h in decrypt(row,root,moves,programs[j])})
                assert size<=best
                if size<best:
                    best=size;best_keys=[]
                best_keys.extend([seed,off,labels[v]] for v in hits)
                if size<=60:raise ValueError("pilot contradicts first exact run")
        print(seed,best,len(best_keys),flush=True)
    files=[Path(__file__),source,HERE/'seeded_block_formula.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,minimum=best,minimizers=best_keys,controls=controls,programs=len(programs),start=START,seeds=16,
        coords='full raw0 nine shared-entry target panels previously exposed; synthetic E5 held out',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
