"""Common root via Hall matching, with exact one-card trajectories for a chosen head layout."""
from collections import deque
import hashlib
import json
from pathlib import Path
import random
import time
from threading import Timer

import numpy as np
from numba import njit
from pysat.card import CardEnc,EncType
from pysat.solvers import Glucose4
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for


def tables(rows,moves):
    n=len(moves[0]);positions=[];gaps=[]
    flat=[]
    for c in range(n):
        positions.append(len(flat))
        for row in rows:
            occ=[t for t,x in enumerate(row) if x==c]
            if occ:
                gaps.extend(v-u-1 for u,v in zip(occ,occ[1:]))
                flat.extend([len(occ),occ[0],*[v-u-1 for u,v in zip(occ,occ[1:])]])
        flat.append(-1)
    maxd=max(map(len,rows))
    mask=np.eye(n,dtype=bool);packed=[]
    for d in range(maxd+1):
        packed.append(np.packbits(np.pad(mask,((0,0),(0,128-n))),axis=1,bitorder='little').copy().view(np.uint64))
        mask=mask[moves[0]]|mask[moves[1]]
    return np.array(positions),np.array(flat),np.array(packed)


@njit
def allowed(c,tag,positions,flat,reach,moves):
    n=len(tag);domain=np.ones(n,np.bool_);i=positions[c]
    while flat[i]>=0:
        k=flat[i];start=flat[i+1];i+=2
        viable=tag!=0
        for b in range(k-2,-1,-1):
            v=np.zeros(2,np.uint64)
            for h in range(n):
                if viable[h]:v[h//64]|=np.uint64(1)<<np.uint64(h%64)
            new=np.zeros(n,np.bool_);d=flat[i+b]
            for h in range(n):
                for move in range(2):
                    if tag[h] & (1<<move):
                        k0=moves[move,h]
                        if (reach[d,k0,0]&v[0]) or (reach[d,k0,1]&v[1]):new[h]=True
            viable=new
        i+=k-1
        v=np.zeros(2,np.uint64)
        for h in range(n):
            if viable[h]:v[h//64]|=np.uint64(1)<<np.uint64(h%64)
        for h in range(n):
            if not ((reach[start,h,0]&v[0]) or (reach[start,h,1]&v[1])):domain[h]=False
        if not np.any(domain):break
    return domain


def hall(doms):
    match=maximum_bipartite_matching(csr_matrix(doms),perm_type='column')
    if min(match)>=0:return [],match.tolist()
    left=set(np.flatnonzero(match<0));stack=list(left);back={h:c for c,h in enumerate(match)}
    while stack:
        c=stack.pop()
        for h in np.flatnonzero(doms[c]):
            nxt=back.get(h)
            if nxt is not None and nxt not in left:left.add(nxt);stack.append(nxt)
    assert np.count_nonzero(np.any(doms[sorted(left)],axis=0))<len(left)
    return sorted(map(int,left)),None


def search(rows,moves,seed,cap=60,rounds=256):
    n=len(moves[0]);ctx=tables(rows,moves);rng=random.Random(seed)
    var=lambda h,k:int(1+2*h+k)
    solver=Glucose4()
    for h in range(n):
        solver.add_clause([-var(h,0),-var(h,1)])
        for k in range(2):
            for l in range(2):solver.add_clause([-var(h,k),-var(moves[k,h],l)])
    card=CardEnc.equals(list(range(1,2*n+1)),37,encoding=EncType.totalizer)
    solver.append_formula(card.clauses)
    start=time.monotonic();history=[];best=-1;fit=None;status='budget'
    for turn in range(rounds):
        left=cap-(time.monotonic()-start)
        if left<=0:break
        timer=Timer(left,solver.interrupt);timer.start()
        try:res=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join();solver.clear_interrupt()
        if res is None:break
        if not res:status='infeasible';break
        model=set(solver.get_model());tag=np.array([sum(1<<k for k in range(2) if var(h,k) in model) for h in range(n)])
        domains=np.array([allowed(c,tag,*ctx,moves) for c in range(n)])
        witness,root=hall(domains)
        if root is not None:
            fit=dict(slots=root,tags=tag.tolist());status='compatible';break
        matching=maximum_bipartite_matching(csr_matrix(domains),perm_type='column')
        best=max(best,int(sum(matching>=0)))
        empty=np.flatnonzero(~np.any(domains,axis=1))
        certs=[[int(c)] for c in rng.sample(empty.tolist(),min(6,len(empty)))] if len(empty) else [witness]
        for group in certs:
            missing=[(h,k) for h in range(n) for k in range(2) if not(tag[h]&(1<<k))]
            rng.shuffle(missing);loose=tag.copy();necessary=[]
            for h,k in missing:
                loose[h]|=1<<k
                union=np.any(np.array([allowed(c,loose,*ctx,moves) for c in group]),axis=0)
                if np.count_nonzero(union)>=len(group):
                    loose[h]^=1<<k;necessary.append(var(h,k))
            assert np.count_nonzero(np.any(np.array([allowed(c,loose,*ctx,moves) for c in group]),axis=0))<len(group)
            solver.add_clause(necessary)
            history.append([group,necessary])
    solver.delete()
    return dict(status=status,layouts=turn+int(res is not None) if 'res' in locals() else 0,best_matching=83 if fit else best,
                fit=fit,certificates=history,seconds=time.monotonic()-start)


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    prior=here/'common_cycle_guard.json'
    seeds=[int(k) for k,x in json.loads(prior.read_bytes())['seed_untouched'].items() if not x]
    results={};controls=[]
    for seed in seeds:
        base=np.array(rows_for(seed)[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
        moves=np.array([np.argsort(base),np.argsort(delta[base])])
        rng=random.Random(seed);tag=np.zeros(83,dtype=int);guard=set()
        for attempt in range(1000):
            tag[:]=0;guard.clear()
            for h in rng.sample(range(83),83):
                opts=[k for k in range(2) if moves[k,h]!=h and tag[moves[k,h]]==0]
                if h in guard or not opts:continue
                k=rng.choice(opts);tag[h]=1<<k;guard.add(moves[k,h])
                if np.count_nonzero(tag)==37:break
            if np.count_nonzero(tag)==37:break
        assert np.count_nonzero(tag)==37
        root=rng.sample(range(83),83);plant=[]
        for row in rows:
            d=root.copy();ct=[]
            for _ in row:
                h=rng.choice(np.flatnonzero(tag));ct.append(d[h]);d=[d[j] for j in np.argsort(moves[int(tag[h]==2)])]
            plant.append(ct)
        ctx=tables(plant,moves)
        assert all(allowed(c,tag,*ctx,moves)[root.index(c)] for c in range(83))
        controls.append(hashlib.sha256(bytes(root+tag.tolist())).hexdigest())
        z=search(rows,moves,seed)
        print(seed,z['status'],z['layouts'],z['best_matching'],len(z['certificates']),round(z['seconds'],2),flush=True)
        results[seed]=z
    files=[Path(__file__),prior,corpus,here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_card_hall.json').write_text(json.dumps(dict(results=results,controls=controls,
        coordinates='all nine raw0 full panels; no plaintext or passage hypotheses; all exposed',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

