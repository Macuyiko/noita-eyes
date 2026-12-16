"""Common-shuffle two-card support over every panel; joint pruning of root slots."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from numba import njit
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
from pysat.formula import IDPool
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for


def unary(rows,moves,tags,words):
    inv=np.argsort(moves,axis=1);dom=np.ones((83,83),dtype=bool)
    for row,word in zip(rows,words):
        ok=np.ones_like(dom)
        for t in range(len(row)-1,-1,-1):
            c=row[t]
            if t<len(word):
                k=word[t];ok=ok[:,inv[k]];ok[c]&=tags==k+1
            else:
                a=ok[:,inv[0]];b=ok[:,inv[1]]
                ok=a|b;ok[c]=(a[c]&(tags==1))|(b[c]&(tags==2))
        dom &= ok
    return dom


@njit
def relation(flat,ends,words,depth,x,y,nexts,mask):
    total=nexts.shape[1];allowed=np.ones(total,np.bool_)
    a=np.empty(total,np.bool_);b=np.empty_like(a)
    for panel in range(len(ends)-1):
        a[:]=True
        lo=ends[panel];hi=ends[panel+1]
        while hi>lo and flat[hi-1]!=x and flat[hi-1]!=y:hi-=1
        for t in range(hi-1,lo-1,-1):
            kind=1 if flat[t]==x else (2 if flat[t]==y else 0)
            k=words[panel,t-lo] if t-lo<depth else -1
            for z in range(total):
                b[z]=((k!=1 and mask[kind,0,z] and a[nexts[0,z]]) or
                      (k!=0 and mask[kind,1,z] and a[nexts[1,z]]))
            a,b=b,a
        for z in range(total):allowed[z]&=a[z]
    return allowed.reshape((83,83))


def geometry(moves,tag):
    a,b=np.indices((83,83)).reshape(2,-1);inv=np.argsort(moves,axis=1)
    nxt=np.array([inv[k,a]*83+inv[k,b] for k in (0,1)])
    mask=np.array([[(tag==k+1).sum()-(tag[a]==k+1).astype(int)-(tag[b]==k+1).astype(int)>0 for k in (0,1)],
                   [tag[a]==k+1 for k in (0,1)],[tag[b]==k+1 for k in (0,1)]])
    return nxt, mask & (a!=b)


def common_root(dom,all_pairs,slots):
    n=len(dom);pool=IDPool()
    lit={(x,h):pool.id((x,int(h))) for x in range(n) for h in np.flatnonzero(dom[x])}
    with Cadical195() as solver:
        for index in (0,1):
            for value in range(n):
                choices=[z for t,z in lit.items() if t[index]==value]
                solver.append_formula(CardEnc.equals(choices,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        learned=set();history=[]
        root=np.array(slots)
        for _ in range(len(all_pairs)+1):
            bad=[i for i,(x,y,rel) in enumerate(all_pairs) if not rel[root[x],root[y]]]
            history.append(len(bad))
            if not bad:return dict(status='compatible',slots=root.tolist(),rounds=history,learned=len(learned))
            for i in bad:
                assert i not in learned
                learned.add(i);x,y,rel=all_pairs[i]
                for h in np.flatnonzero(dom[x]):
                    good=np.flatnonzero(dom[y]&rel[h])
                    if len(good)<dom[y].sum():
                        solver.add_clause([-lit[x,h],*[lit[y,j] for j in good]])
            if not solver.solve():return dict(status='infeasible',rounds=history,learned=len(learned))
            model=set(solver.get_model())
            for (c,h),z in lit.items():
                if z in model:root[c]=h
    raise AssertionError('root refinement exceeded finite pair count')

def evaluate(rows,moves,tag,slots,depth):
    words=[]
    for row in rows:
        deck=np.argsort(slots);w=[]
        for c in row[:depth]:
            k=tag[np.flatnonzero(deck==c)[0]]-1
            assert k>=0
            w.append(k);deck=deck[moves[k]]
        words.append(w)
    dom=unary(rows,moves,tag,words)
    order=sorted(range(83),key=lambda c:(int(dom[c].sum()),c))[:24]
    flat=np.concatenate(rows);ends=np.cumsum([0]+list(map(len,rows)));words=np.array(words,dtype=int)
    nxt,mask=geometry(moves,tag);pairs=[];constraints=[];empty=[];free_tests=[]
    for x,y in itertools.combinations(order,2):
        rel=relation(flat,ends,words,depth,x,y,nxt,mask)
        if not rel.any():empty.append([x,y])
        pairs.append([x,y,int(rel.sum())]);constraints.append((x,y,rel))
    for x,y in empty:
        rel=relation(flat,ends,words,0,x,y,nxt,mask)
        free_tests.append([x,y,int(rel.sum())])
    reduced=dom.copy()
    while True:
        before=reduced.sum()
        for x,y,rel in constraints:
            reduced[x]&=(rel & reduced[y][None,:]).any(axis=1)
            reduced[y]&=(rel & reduced[x][:,None]).any(axis=0)
        if reduced.sum()==before:break
    matched=int(sum(maximum_bipartite_matching(csr_matrix(reduced),perm_type='column')>=0))
    earlier={tuple(sorted((x,y))) for x,y,_ in constraints}
    for x,y in itertools.combinations(range(83),2):
        if (x,y) not in earlier:
            constraints.append((x,y,relation(flat,ends,words,depth,x,y,nxt,mask)))
    full=common_root(dom,constraints,slots)
    print('all pairs',full['status'],full['rounds'],flush=True)
    return dict(full=full,order=order,pairs=pairs,empty=empty,unfrozen=free_tests,matched=matched,
                prior_sizes=dom.sum(axis=1).tolist(),sizes=reduced.sum(axis=1).tolist())


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    first=here/'guarded_card_hall.json';last=here/'guarded_prefix_tail.json'
    heads=json.loads(first.read_bytes())['results'];lastfit=json.loads(last.read_bytes())['results']
    results={};controls={}
    for seed,tail in lastfit.items():
        if 'repaired_slots' not in tail[-1]:continue
        base=np.array(rows_for(int(seed))[0]);d=np.arange(83);d[:16]=(np.arange(16)+1)%16
        moves=np.array([base,d[base]]);tags=np.array(heads[seed]['fit']['tags']);slots=np.array(tail[-1]['repaired_slots'])
        rng=np.random.default_rng(int(seed));plant=[]
        for row in rows:
            deck=np.argsort(slots);ct=[]
            for h in rng.choice(np.flatnonzero(tags),size=len(row)):
                ct.append(int(deck[h]));deck=deck[moves[tags[h]-1]]
            plant.append(ct)
        # Test the true root for each of the 276 selected plant pairs individually.
        words=[]
        for row in plant:
            deck=np.argsort(slots);w=[]
            for c in row[:12]:
                k=tags[np.flatnonzero(deck==c)[0]]-1;w.append(k);deck=deck[moves[k]]
            words.append(w)
        dom=unary(plant,moves,tags,words);order=sorted(range(83),key=lambda c:(int(dom[c].sum()),c))[:24]
        nx,mask=geometry(moves,tags);flat=np.concatenate(plant);ends=np.cumsum([0]+list(map(len,plant)))
        for x,y in itertools.combinations(order,2):
            assert relation(flat,ends,np.array(words),12,x,y,nx,mask)[slots[x],slots[y]]
        controls[seed]=hashlib.sha256(bytes(slots.tolist()+tags.tolist())).hexdigest()
        out=evaluate(rows,moves,tags,slots,12);results[seed]=out
        print(seed,len(out['empty']),out['matched'],sum(z==0 for x,y,z in out['unfrozen']),flush=True)
    files=[Path(__file__),first,last,corpus,here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_pair_paths.json').write_text(json.dumps(dict(results=results,controls=controls,coordinates='raw0 all nine complete panels; raw0:12 schedules from N1643; previously exposed',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

