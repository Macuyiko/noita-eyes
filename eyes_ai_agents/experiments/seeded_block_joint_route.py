"""Construct simultaneous block permutations with future individual-card feasibility."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from seeded_block_returns import rows_for

HERE=Path(__file__).resolve().parent


def tables(row,base,block,heads,root):
    n=len(row)
    exits=base[block]
    def observe(m,t):
        if t<n:m[row[t],~heads]=False
        if t:m[row[t-1],heads]=False
    suffix=np.ones((n+1,83,83),dtype=bool)
    observe(suffix[n],n)
    for t in range(n-1,-1,-1):
        m=suffix[t+1][:,base].copy()
        m[:,block]=m[:,block].any(axis=1)[:,None]
        observe(m,t);suffix[t]=m
    f=np.zeros((83,83),dtype=bool);f[root,np.arange(83)]=True
    for t in range(n+1):
        observe(f,t)
        both=f&suffix[t]
        if (maximum_bipartite_matching(csr_matrix(both),perm_type='column')<0).any():
            return suffix,t
        nxt=np.empty_like(f);nxt[:,base]=f
        nxt[:,exits]=f[:,block].any(axis=1)[:,None];f=nxt
    return suffix,None


def route(row,root,base,block,heads,suffix,rng):
    deck=root.copy();exits=base[block];choices=[]
    for t,c in enumerate(row):
        h=int(np.flatnonzero(deck==c)[0])
        assert heads[h]
        cards=deck[block]
        ok=suffix[t+1][np.ix_(cards,exits)]
        costs=rng.random(ok.shape)+100*(~ok)
        _,dest=linear_sum_assignment(costs)
        if not ok[np.arange(len(cards)),dest].all():break
        nxt=np.empty_like(deck);nxt[base]=deck
        nxt[exits[dest]]=cards
        assert not heads[np.flatnonzero(nxt==c)[0]]
        deck=nxt;choices.append(dest.tolist())
    return choices


def replay(row,root,base,block,heads,choices):
    deck=root.tolist();out=[]
    for c,perm in zip(row,choices):
        h=deck.index(c)
        assert sorted(perm)==list(range(16)) and heads[h]
        out.append(h)
        move=base.copy();move[block]=base[block[np.array(perm)]]
        assert not heads[move[h]]
        deck=[deck[j] for j in np.argsort(move)]
    return out


def evaluate(rows,root,base,block,heads,rng):
    report={}
    for name,row in rows.items():
        suffix,fail=tables(row,base,block,heads,root)
        best=[]
        if fail is None:
            for _ in range(8):
                cand=route(row,root,base,block,heads,suffix,rng)
                if len(cand)>len(best):best=cand
                if len(best)==len(row):break
        replay(row,root,base,block,heads,best)
        report[name]=dict(hall_failure=fail,depth=len(best),schedule=best)
    return report


def main():
    source=HERE.parent/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=HERE/'seeded_block_head_witness.json'
    chosen=random.Random(1653).sample(json.loads(prior.read_bytes())['witnesses'],12)
    out=[]
    for index,(seed,offset,read) in enumerate(chosen):
        root,base=map(np.array,rows_for(seed))
        block=(offset+np.arange(16))%83;heads=np.zeros(83,bool);heads[read]=True
        rng=np.random.default_rng(165300+index)
        report=evaluate(rows,root,base,block,heads,rng)
        record=dict(seed=seed,offset=offset,heads=read,target=report)
        if index<4:
            # One fixed move per input head, with a legal departure for every readable head.
            moves={}
            for h in read:
                while True:
                    m=base.copy();m[block]=base[rng.permutation(block)]
                    if not heads[m[h]]:break
                moves[h]=m
            plant={};truth={}
            lookup=rng.choice(read,83)
            for name,row in rows.items():
                deck=root.copy();ct=[];schedule=[]
                for c in row:
                    h=lookup[c];ct.append(int(deck[h]));deck=deck[np.argsort(moves[h])]
                    schedule.append([int(np.flatnonzero(base[block]==j)[0]) for j in moves[h][block]])
                plant[name]=ct
                assert replay(ct,root,base,block,heads,schedule)==lookup[row].tolist()
            control=evaluate(plant,root,base,block,heads,rng)
            assert all(v['hall_failure'] is None for v in control.values())
            record['plant_depths']={n:v['depth'] for n,v in control.items()}
            record['plant_hash']=hashlib.sha256(bytes(root.tolist()+[int(j) for h in read for j in moves[h]]+lookup.tolist())).hexdigest()
        out.append(record)
    paths=[source,prior,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,coords='raw0 all nine full previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),separators=(',',':')))
    for kind in ('target','plant_depths'):
        scores=[[r['depth'] if kind=='target' else r for r in x[kind].values()] for x in out if kind in x]
        print(kind,[sum(t==len(row) for t,row in zip(vals,rows.values())) for vals in scores])
    print('hall',sum(r['hall_failure'] is not None for x in out for r in x['target'].values()))


if __name__=='__main__':
    main()
