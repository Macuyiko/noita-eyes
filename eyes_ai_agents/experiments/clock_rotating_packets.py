"""Fit saturated independent masks on cycles using Hall inequalities on packet counts."""
import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

here=Path(__file__).parent
source=here.parent/'data/corpus.json'
lengths=np.array([1,2,*range(3,84,2)])


def masks(rows):
    support=[]
    for row in rows:
        sites=[[t for t,c in enumerate(row) if c==a] for a in range(83)]
        panel=[]
        for m in lengths:
            t=np.arange(m)
            read=(t%2==0)&(t<2*(m//2))
            panel.append(np.array([read[(t[:,None]+s)%m].all(axis=1) if s else np.ones(m,bool)
                                   for s in sites]))
        support.append(panel)
    return support


def evaluate(panel,counts):
    chart=np.concatenate([np.tile(mat,(1,k)) for mat,k in zip(panel,counts) if k],axis=1)
    owner=maximum_bipartite_matching(csr_matrix(chart),perm_type='row')
    if (owner>=0).all():
        return owner.tolist(),None
    labels=set(range(83))-set(owner)
    while True:
        neighbors=chart[list(labels)].any(axis=0)
        reached=set(owner[neighbors])
        assert -1 not in reached
        if reached<=labels:break
        labels.update(reached)
    coefficients=tuple(int(mat[list(labels)].any(axis=0).sum()) for mat in panel)
    assert np.dot(coefficients,counts)<len(labels)
    return None,(coefficients,len(labels))


def solve(rows,cap):
    support=masks(rows)
    cuts={}
    witnesses=[]
    def add(co,rhs):
        cuts[co]=max(rhs,cuts.get(co,0))
    for p,panel in enumerate(support):
        for c in range(83):
            add(tuple(int(mat[c].sum()) for mat in panel),1)
    for iteration in range(cap):
        A=np.array([lengths,*cuts],float)
        result=milp(84*(lengths%2)+1,integrality=np.ones(len(lengths)),
                    bounds=Bounds(np.zeros(len(lengths)),83//lengths),
                    constraints=LinearConstraint(A,[83,*cuts.values()],[83,*[np.inf]*len(cuts)]),
                    options={'mip_rel_gap':0})
        if result.status==2:
            return dict(status='excluded',iterations=iteration,cuts=len(cuts),witnesses=witnesses)
        assert result.success
        counts=np.rint(result.x).astype(int)
        assert lengths@counts==83
        layouts=[]
        for panel in support:
            layout,cut=evaluate(panel,counts)
            if cut:add(*cut)
            layouts.append(layout)
        if all(layout is not None for layout in layouts):
            cycles=[int(m) for m,count in zip(lengths,counts) for _ in range(count)]
            return dict(status='fit',iterations=iteration+1,cuts=len(cuts),cycles=cycles,
                        layouts=layouts,width=sum(m//2 for m in cycles),
                        period=math.lcm(*(m for m in cycles if m!=1)))
        if iteration<10:witnesses.append(counts.tolist())
    return dict(status='capped',cuts=len(cuts),witnesses=witnesses)


def check(rows,cycles,layouts):
    width=sum(m//2 for m in cycles)
    for row,deck in zip(rows,layouts):
        assert sorted(deck)==list(range(83))
        lanes=[deck.index(c) for c in row]
        for t,x in enumerate(lanes):
            offset=0
            for m in cycles:
                if x<offset+m:break
                offset+=m
            pos=(x-offset+t)%m
            assert pos%2==0 and pos<2*(m//2)
    return width


def plant(template,cycles,rng):
    choices=[(j,m) for j,m in enumerate(cycles) for _ in range(m//2)]
    offsets=np.cumsum([0,*cycles])
    rows=[];layouts=[]
    for ref in template:
        deck=rng.sample(range(83),83)
        row=[]
        for t in range(len(ref)):
            j,m=rng.choice(choices)
            h=2*rng.randrange(m//2)
            row.append(deck[offsets[j]+(h-t)%m])
        rows.append(row);layouts.append(deck)
    check(rows,cycles,layouts)
    return rows,layouts


if __name__=='__main__':
    full=json.loads(source.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    cycles=[7,15,21,19,21]
    synth,keys=plant(rows,cycles,random.Random(1980001))
    cnt=np.array([cycles.count(m) for m in lengths])
    assert all(evaluate(panel,cnt)[1] is None for panel in masks(synth))
    control=solve(synth,1000)
    if control['status']=='fit':check(synth,control['cycles'],control['layouts'])
    result=solve(rows,1000)
    if result['status']=='fit':check(rows,result['cycles'],result['layouts'])
    print([(d['status'],d.get('cycles'),d.get('iterations'),d['cuts']) for d in [control,result]])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=result,control=control,
        planted_key_hash=hashlib.sha256(json.dumps(keys).encode()).hexdigest(),
        coordinates='All raw[1,end), previously exposed, arbitrary private layouts; maximum independent read set on each individual cycle, sharing all packet lengths. Even cycles of maximal occupancy reduce to 2-cycles.',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))}),indent=1))
