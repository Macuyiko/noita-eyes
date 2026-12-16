"""Common-state ciphertext prefix tree, exact for one independently tracked card per path."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from guarded_opening_reduction import allowed
from guarded_forward_cert import deficient_set, rows_for

HERE = Path(__file__).resolve().parent


def screen(rows, tags, moves):
    dest = np.argsort(moves, axis=1)
    n = len(rows)
    bits = np.arange(83,dtype=np.uint64)
    def matrix(v):
        return ((v[:,bits//64]>>(bits%64))&1).T.astype(bool)
    def step(v, c, k):
        a = v[dest[k]].copy()
        a[tags!=k+1,c//64] &= ~(np.uint64(1)<<np.uint64(c%64))
        return a
    @lru_cache(None)
    def suffix(i,t):
        word=np.array(rows[i][t:],dtype=np.int64)
        return allowed(word,np.full(len(word),-1),tags,dest)
    def paths(indices,t):
        if len(indices)==1:
            return suffix(indices[0],t)
        merged=np.full((83,2),np.iinfo(np.uint64).max)
        by_card={}
        for i in indices:
            if t<len(rows[i]):
                by_card.setdefault(rows[i][t],[]).append(i)
        for c,group in by_card.items():
            tail=paths(group,t+1)
            merged &= step(tail,c,0) | step(tail,c,1)
        return merged
    empty=np.full((83,2),np.iinfo(np.uint64).max)
    @lru_cache(None)
    def header(mask,k):
        group=[i for i in range(n) if mask>>i&1]
        if not group:
            return empty,empty
        # The post-header permutation is identical for all panels in the group.
        merged=paths(group,1)[dest[k]].copy()
        separate=empty.copy()
        for i in group:
            c=rows[i][0]
            merged[tags!=k+1,c//64] &= ~(np.uint64(1)<<np.uint64(c%64))
            separate &= step(suffix(i,1),c,k)
        return merged,separate
    records=[]
    full=(1<<n)-1
    for mask in range(full+1):
        a,ai=header(full^mask,0)
        b,bi=header(mask,1)
        m=matrix(a&b); prior=matrix(ai&bi)
        assert np.all(~m|prior)
        records.append(dict(header=mask,independent=deficient_set(prior),tree=deficient_set(m),
                            slot_pairs_removed=int(prior.sum()-m.sum())))
    return records,header


def main():
    source=HERE.parent/'data/corpus.json'
    names=list(json.loads(source.read_bytes())['full'])
    rows=list(json.loads(source.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    hf=HERE/'guarded_card_hall.json'
    layouts=json.loads(hf.read_bytes())['results']
    results={}
    for seed in ('1602763854','1602763856','1602763860','1602763862'):
        tags=np.array(layouts[seed]['fit']['tags'])
        base=np.array(rows_for(int(seed))[0]);moves=np.array([base,np.where(base<16,(base+1)%16,base)])
        records,_=screen(rows,tags,moves)
        rng=random.Random(int(seed))
        root=rng.sample(range(83),83)
        lookup={c:rng.choice(np.flatnonzero(tags)) for c in range(83)}
        plant=[];mask=0
        for i,row in enumerate(rows):
            deck=root.copy();out=[]
            for t,c in enumerate(row):
                h=lookup[c];k=int(tags[h])-1
                if t==0:mask |= k<<i
                out.append(int(deck[h]));deck=np.array(deck)[moves[k]].tolist()
            plant.append(out)
        controls,head=screen(plant,tags,moves)
        x=head(511^mask,0)[0]&head(mask,1)[0]
        assert all((int(x[j,c//64])>>(c%64))&1 for j,c in enumerate(root))
        results[seed]=dict(target=records,plant_true_header=mask,plant_header_survivors=sum(r['tree'] is None for r in controls),
                           plant_key_sha256=hashlib.sha256(bytes(root+tags.tolist()+base.tolist()+list(map(int,lookup.values())))).hexdigest())
        print(seed,sum(r['independent'] is None for r in records),sum(r['tree'] is None for r in records),
              max(r['slot_pairs_removed'] for r in records),flush=True)
    files=[source,hf,Path(__file__),HERE/'guarded_opening_reduction.py',HERE/'guarded_forward_cert.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,panel_bit_order=names,
        coords='full raw0 nine panels; header mask bit 1 selects second row',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':
    main()
