"""Rare exceptions to output-determined next states in reversible online decoding."""
from itertools import combinations,product
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
import hashlib,json,random
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def graph(rows):
    pairs={(a,b) for r in rows for a,b in zip([83]+r,r)}
    return {tuple(sorted(p)) for p in pairs}


def anchors(edges,k):
    neigh=[set() for _ in range(84)]
    for a,b in edges:neigh[a].add(b);neigh[b].add(a)
    best=[]
    for i in range(84):
        clique=[i];cand=neigh[i].copy()
        while cand and len(clique)<k:
            x=max(cand,key=lambda j:(len(cand&neigh[j]),-j))
            clique.append(x);cand &=neigh[x]
        if len(clique)>len(best):best=clique
    return best


def deletion(rows,k,budget):
    edges=graph(rows);pool=IDPool()
    ex=[pool.id(('ex',a)) for a in range(83)]
    table=[[pool.id((a,c)) for c in range(k)] for a in range(84)]
    clauses=[]
    for row in table:
        clauses.append(row)
        clauses.extend([-a,-b] for a,b in combinations(row,2))
    for a,b in edges:
        flex=[ex[j] for j in (a,b) if j<83]
        clauses.extend(flex+[-table[a][c],-table[b][c]] for c in range(k))
    for i,a in enumerate(anchors(edges,k)):clauses.append([table[a][i]])
    clauses+=CardEnc.atmost(ex,bound=budget,vpool=pool,encoding=EncType.seqcounter).clauses
    return clauses,ex


def deleted_candidates(rows,k,budget,cap):
    clauses,ex=deletion(rows,k,budget)
    with Solver(name='cadical195',bootstrap_with=clauses) as sat:
        for _ in range(cap):
            if not sat.solve():return
            model=set(sat.get_model());chosen=[i for i,v in enumerate(ex) if v in model]
            yield chosen
            # Enumerate exact sets, including possible supersets at a higher budget.
            sat.add_clause([-v if v in model else v for v in ex])
        yield None


def fit(rows,k,exc,limit=20000):
    # Only the exceptional outputs need state-dependent transitions. A normal
    # output has one common destination but may be read in several source states.
    pool=IDPool();cnf=[]
    def one(obj):
        r=[pool.id((obj,s)) for s in range(k)]
        cnf.append(r);cnf.extend([-a,-b] for a,b in combinations(r,2));return r
    normal={c:one(('dest',c)) for c in range(84) if c not in exc}
    edges=graph(rows)
    for i,c in enumerate(anchors([(a,b) for a,b in edges if a not in exc and b not in exc],k)):
        cnf.append([normal[c][i]])
    for a,b in edges:
        if a not in exc and b not in exc:cnf.extend([-x,-y] for x,y in zip(normal[a],normal[b]))
    avail={c:[pool.id(('available',c,s)) for s in range(k)] for c in exc}
    transitions={c:[one(('transition',c,s)) for s in range(k)] for c in exc}
    visits=[]
    for i,row in enumerate(rows):
        before=normal[83]
        for t,c in enumerate(row):
            if c in exc:
                after=one(('after',i,t))
                for s in range(k):
                    cnf.append([-before[s],avail[c][s]])
                    cnf.append([-after[s],-avail[c][s]])
                    for u in range(k):cnf.append([-before[s],-after[u],transitions[c][s][u]])
            else:
                after=normal[c]
                if t and row[t-1] in exc:cnf.extend([-x,-y] for x,y in zip(before,after))
            visits.append((before,c,after))
            before=after
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(limit);ok=sat.solve_limited()
        if not ok:return 'excluded' if ok is False else 'capped',None
        model=set(sat.get_model())
    def color(v):return next(s for s,x in enumerate(v) if x in model)
    table=[{} for _ in range(k)]
    for before,c,after in visits:
        s,u=color(before),color(after)
        assert table[s].setdefault(c,u)==u
    root=color(normal[83])
    for row in rows:
        s=root
        for c in row:
            s=table[s][c]
            assert c not in table[s]
    mult=[c for c in range(83) if len({m[c] for m in table if c in m})>1]
    assert set(mult)<=set(exc)
    return 'replay',dict(root=root,table=table,exceptions=mult)


def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full'];rows=list(raw.values())
    assert sum(map(len,rows))==1036
    results={}
    for k in (6,5):
        for b in range(6):
            options=[]
            for opt in deleted_candidates(rows,k,b,1):
                if opt is not None:options.append(opt)
            print('deletion',k,b,options,flush=True)
            if options:
                results[k]=dict(minimum_deletions=b,first=options[0])
                break
    paths=[src,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(bounds=results,coords='raw0 all nine common entry, no plaintext equality or alphabet cap',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
