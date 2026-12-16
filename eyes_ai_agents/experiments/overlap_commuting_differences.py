"""Class-blind aligned-read obstruction for commuting rows; test one extra shared trigger separately."""
from collections import defaultdict
from functools import reduce
from itertools import combinations
from math import gcd
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form
from anonymous_guarded_overlap import make,fold

HERE=Path(__file__).resolve().parent


def basis(gens):
    if not gens:return ()
    h=hermite_normal_form(Matrix(list(gens)).T)
    return tuple(tuple(map(int,h.col(i))) for i in range(h.cols))


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def neg(a):
    return tuple(-x for x in a)


def collision(rows,edits,insertion=8):
    # For equal aligned reads, X_q = X_p + phase_p - phase_q.
    # Shared moves cancel. Generators are the two edit deltas and West insertion.
    graph=defaultdict(list)
    for i in range(len(rows[0])):
        labels=[rows[0][i],rows[1][i+(i>=insertion)],rows[2][i]]
        phases=[tuple([int(p==panel and i>col) for col,panel in edits]+[int(p==1 and i>=insertion)]) for p in range(3)]
        common=[p for p in range(3) if (i,p) not in edits]
        for p,q in combinations(common,2):
            a=p,labels[p];b=q,labels[q]
            diff=add(phases[p],neg(phases[q]))
            graph[a].append((b,diff))
            graph[b].append((a,neg(diff)))
    seen={}
    for root in graph:
        if root in seen:continue
        rel=set();stack=[root];nodes=[];seen[root]=(0,0,0)
        while stack:
            a=stack.pop();nodes.append(a)
            for b,d in graph[a]:
                cand=add(seen[a],d)
                if b not in seen:
                    seen[b]=cand;stack.append(b)
                elif cand!=seen[b]:rel.add(add(cand,neg(seen[b])))
        lattice=basis(rel)
        for a,b in combinations(nodes,2):
            if a[0]!=b[0]:continue
            delta=add(seen[a],neg(seen[b]))
            if delta==(0,0,0) or (lattice and basis([*lattice,delta])==lattice):
                return dict(panel=a[0],labels=[a[1],b[1]],difference=delta,lattice=lattice)
    return None


def physical(seed):
    rng=random.Random(seed)
    ordinary=rng.choices(range(15),k=45)
    edits=[(10,0),(41,2)]
    # Commuting translations on a noncyclic 6 by 8 orbit; unrelated entry decks.
    moves=[(rng.randrange(6),rng.randrange(8)) for _ in range(18)]
    roots=[rng.sample(range(83),83) for _ in range(3)]
    rows=[]
    for p in range(3):
        word=ordinary.copy()
        for j,(i,panel) in enumerate(edits):
            if panel==p:word[i]=15+j
        if p==1:word.insert(8,17)
        u=v=0;ct=[]
        for a in word:
            h,k=divmod(a,8)
            ct.append(roots[p][((h-u)%6)*8+(k-v)%8])
            x,y=moves[a];u+=x;v+=y
        rows.append(ct)
    assert collision(rows,edits) is None
    return hashlib.sha256(json.dumps([moves,roots]).encode()).hexdigest()


def main():
    source=HERE.parent/'data/corpus.json'
    allrows=json.loads(source.read_bytes())['full']
    assert sum(map(len,allrows.values()))==1036
    rows=[allrows[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    prior=HERE/'triple_branch_gap.json'
    cases=next(r['solutions'] for r in json.loads(prior.read_bytes())['results'] if r['w4_omitted']==67)
    controls=[physical(i) for i in range(1609,1625)]
    out=[]
    for case in cases:
        edits=[tuple(e) for e in case]
        out.append(dict(edits=case,collision=collision(rows,edits)))
    hidden=[]
    for later in (39,41):
        edits=[(10,0),(later,2)]
        base=make(rows,edits,True)
        assert not fold(*base,True)
        for i in range(45):
            if i in (10,later):continue
            raw,starts,ends,classes,tokens=[x.copy() for x in base]
            selected=(tokens==i)
            assert selected.sum()==3
            classes[selected]=1;tokens[selected]=46
            if fold(raw,starts,ends,classes,tokens,True):hidden.append([later,i])
    count=sum(r['collision'] is not None for r in out)
    print('abelian excluded',count,'/120; extra placements',hidden)
    files=(source,prior,Path(__file__),HERE/'anonymous_guarded_overlap.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(cases=out,hidden=hidden,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
