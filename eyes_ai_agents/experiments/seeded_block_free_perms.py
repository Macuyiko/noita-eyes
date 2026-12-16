"""Projection and deterministic replay cuts for completely free internal permutation rows."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from pysat.solvers import Cadical195
from crib_seed_unknown_classes import rows_for
from seeded_block_joint_route import tables

HERE=Path(__file__).resolve().parent


def requirements(rows,root,base,B,H,include_coords=False):
    outside=np.flatnonzero(~np.isin(np.arange(83),B))
    result=[]
    for row in rows:
        suffix,_=tables(row,base,B,H,root)
        f=np.zeros((83,83),bool);f[root,np.arange(83)]=True
        for t,c in enumerate(row):
            f[c]&=H
            if t:f[row[t-1]]&=~H
            v=suffix[t+1]
            hs=tuple(np.flatnonzero(f[c]&suffix[t,c]).tolist())
            assert hs
            must=~(f[:,outside]&v[:,base[outside]]).any(axis=1)
            rect=set()
            for a in np.flatnonzero(must):
                left=tuple(np.flatnonzero(f[a,B]).tolist())
                right=tuple(np.flatnonzero(v[a,base[B]]).tolist())
                assert left and right
                if len(left)+len(right)<=16:
                    rect.add((left,right))
            if rect:result.append((t,hs,rect) if include_coords else (hs,rect))
            nxt=np.empty_like(f);nxt[:,base]=f;nxt[:,base[B]]=f[:,B].any(axis=1)[:,None];f=nxt
    return result


def edge(k,i,j):return int(1+256*k+16*i+j)


def head(h):return 520+int(h)


def search(rows,root,base,B,H,req,n):
    pos={int(h):i for i,h in enumerate(B)}
    with Cadical195() as sat:
        for k in range(n):
            for i in range(16):
                for ls in ([edge(k,i,j) for j in range(16)],[edge(k,j,i) for j in range(16)]):
                    sat.add_clause(ls)
                    for a,x in enumerate(ls):
                        for y in ls[:a]:sat.add_clause([-x,-y])
        for h in np.flatnonzero(H):
            if h not in pos:
                assert not H[base[h]]
                continue
            for k in range(n):
                guard=[] if n==1 else ([head(h)] if k==0 else [-head(h)])
                for j in range(16):
                    if H[base[B[j]]]:sat.add_clause(guard+[-edge(k,pos[h],j)])
        for ix,(hs,rect) in enumerate(req):
            bit=700+ix
            if n==2:
                sat.add_clause([-bit]+[head(h) for h in hs])
                sat.add_clause([bit]+[-head(h) for h in hs])
            for k in range(n):
                guard=[] if n==1 else ([bit] if k==0 else [-bit])
                for L,R in rect:sat.add_clause(guard+[edge(k,i,j) for i in L for j in R])
        best=0;added=0
        for attempt in range(101):
            if not sat.solve():return dict(status='excluded',models=attempt,cuts=added,best=best)
            model=set(sat.get_model())
            perms=[[next(j for j in range(16) if edge(k,i,j) in model) for i in range(16)] for k in range(n)]
            classes=np.array([int(n==2 and head(h) in model) for h in range(83)])
            updates=np.tile(base,(n,1))
            for k,p in enumerate(perms):updates[k,B]=base[B[p]]
            bad=[];stops=[]
            for row in rows:
                slots=np.argsort(root);past=[]
                for c in row:
                    h=slots[c]
                    if not H[h]:
                        needed={c};clause=set()
                        for before,a,g,k in reversed(past):
                            local=[pos[before[x]] for x in needed if before[x] in pos]
                            if local:
                                clause.update(-edge(k,i,perms[k][i]) for i in local)
                                if n==2:
                                    clause.add(-head(g) if k else head(g))
                                    needed.add(a)
                        bad.append(sorted(clause));break
                    k=classes[h];past.append((slots,c,h,k));slots=updates[k,slots]
                    assert not H[slots[c]]
                stops.append(len(past))
            best=max(best,min(stops))
            if not bad:return dict(status='replay',models=attempt+1,perms=perms,classes=classes.tolist())
            if attempt==100:break
            for clause in bad:sat.add_clause(clause)
            added+=len(bad)
        return dict(status='cap',models=101,cuts=added,best=best)


def main():
    source=HERE.parent/'data/corpus.json';rows=list(json.loads(source.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    prior=HERE/'seeded_block_joint_route.json';out=[];plants=[]
    for idx,r in enumerate(json.loads(prior.read_bytes())['records']):
        root,base=map(np.array,rows_for(r['seed']));B=(r['offset']+np.arange(16))%83
        H=np.zeros(83,bool);H[r['heads']]=True
        req=requirements(rows,root,base,B,H)
        results=[search(rows,root,base,B,H,req,n) for n in (1,2)]
        out.append(dict(seed=r['seed'],off=r['offset'],cells=len(req),results=results))
        print(idx,[(v['status'],v['models']) for v in results],flush=True)
        if idx<4:
            rng=random.Random(1657+idx);perms=[rng.sample(range(16),16) for _ in range(2)]
            movements=np.tile(base,(2,1))
            for k in range(2):movements[k,B]=base[B[perms[k]]]
            actions={}
            for h in np.flatnonzero(H):
                options=[k for k in range(2) if not H[movements[k,h]]]
                if options:actions[int(h)]=rng.choice(options)
            truth=np.isin(np.arange(83),list(actions));lookup=rng.choices(list(actions),k=83)
            plant=[];streams=[]
            for row in rows:
                deck=root.copy();ct=[];stream=[]
                for c in row:
                    h=lookup[c];k=actions[h];ct.append(int(deck[h]));stream.append((h,k));deck=deck[np.argsort(movements[k])]
                plant.append(ct);streams.append(stream)
            pr=requirements(plant,root,base,B,truth)
            for hs,rect in pr:
                assert any(all(any(perms[actions[h]][i] in R for i in L) for L,R in rect) for h in hs)
            gate=search(plant,root,base,B,truth,pr,2)
            assert gate['status']!='excluded'
            plants.append(dict(gate=gate,key_hash=hashlib.sha256(bytes(root.tolist()+sum(perms,[])+[actions.get(h,2) for h in range(83)]+lookup)).hexdigest()))
    paths=[source,prior,Path(__file__),HERE/'seeded_block_joint_route.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,plants=plants,coords='raw0 all nine shared entry, previously exposed target',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))


if __name__=='__main__':
    main()

