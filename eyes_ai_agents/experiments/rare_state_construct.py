"""Generate candidate exception sets by minimizing monochromatic edges, then replay."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import hashlib,json,random
import numpy as np
from numba import njit
from rare_state_exceptions import ROOT,HERE,graph,fit

@njit
def propose(adj,k,seed,rounds):
    np.random.seed(seed)
    n=len(adj);color=np.random.randint(0,k,n)
    counts=np.zeros((n,k),np.int32)
    tabu=np.zeros((n,k),np.int32)
    for i in range(n):
        for j in range(n):counts[i,color[j]]+=adj[i,j]
    cost=sum([counts[i,color[i]] for i in range(n)])//2
    best=cost;best_state=color.copy()
    for step in range(1,rounds+1):
        best_score=1000;choices=0;v=-1;col=-1
        for i in range(n):
            orig=color[i]
            if counts[i,orig]==0:continue
            for c in range(k):
                if c==orig:continue
                score=counts[i,c]-counts[i,orig]
                if tabu[i,c]>step and cost+score>=best:continue
                if score>best_score:continue
                if score<best_score:choices=0;best_score=score
                choices+=1
                if np.random.randint(choices)==0:v=i;col=c
        if v<0:break
        old=color[v]
        tabu[v,old]=step+np.random.randint(3,12)+cost//2
        for j in range(n):
            if adj[v,j]:
                counts[j,old]-=1;counts[j,col]+=1
        color[v]=col;cost+=best_score
        if cost<best:best=cost;best_state=color.copy()
        if best==0:break
    return best_state


def runjob(job):
    rows,k,exc,limit=job
    status,wit=fit(rows,k,set(exc),limit)
    return dict(k=k,exc=exc,status=status,witness=wit)


def candidate_sets(rows,k):
    edges=graph(rows);adj=np.zeros((84,84),dtype=np.int32)
    for a,b in edges:adj[a,b]=adj[b,a]=1
    out=set()
    for seed in range(96):
        colors=propose(adj,k,143500+seed,2000)
        bad=[e for e in edges if colors[e[0]]==colors[e[1]]]
        out.add(tuple(sorted({v for e in bad for v in e if v<83})))
    return sorted(out,key=lambda v:(len(v),v))


def full_encoder(wit):
    tables=wit['table']
    exits={c:{t[c] for t in tables if c in t} for c in range(83)}
    k=max(map(len,tables))
    if any(sum(s not in exits[c] for c in exits)<k for s in range(len(tables))):return None
    completed=[t.copy() for t in tables]
    for s,t in enumerate(completed):
        for c in range(83):
            if len(t)==k:break
            if c not in t and s not in exits[c] and exits[c]:t[c]=min(exits[c])
    if any(len(t)!=k for t in completed):return None
    for t in completed:
        assert all(c not in completed[u] for c,u in t.items())
    return dict(k=k,root=wit['root'],table=completed)


def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full'];rows=list(raw.values())
    assert sum(map(len,rows))==1036
    jobs=[(rows,k,e,3500) for k in (6,5) for e in candidate_sets(rows,k)]
    print('candidate counts',len(jobs),flush=True)
    with ProcessPoolExecutor(max_workers=10) as pool:
        results=list(pool.map(runjob,jobs,chunksize=2))
    sizes={}
    for r in results:
        if r['witness']:
            complete=full_encoder(r['witness'])
            sizes.setdefault(r['k'],[]).append((len(r['witness']['exceptions']),complete and complete['k']))
            r['complete']=complete
    print({k:sorted(v,key=lambda p:p[0])[:6] for k,v in sizes.items()},flush=True)
    paths=[src,HERE/'rare_state_exceptions.py',HERE/'rare_state_construct.py']
    (HERE/'rare_state_construct.json').write_text(json.dumps(dict(results=results,coords='raw0 full shared root; target exposed',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
