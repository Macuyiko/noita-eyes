"""A vertex of a hidden undirected walk gives a binary track in every panel."""
from itertools import pairwise
import hashlib
import json
from pathlib import Path
import random

from pysat.card import ITotalizer
from pysat.formula import IDPool
from pysat.solvers import Solver

ROOT=Path(__file__).resolve().parents[1]


def incidence(rows, budget, enumerate_types=False):
    pool=IDPool()
    labels=sorted(set().union(*map(set,rows)))
    one={c:pool.id(('one',c)) for c in labels}
    two={c:pool.id(('two',c)) for c in labels}
    clauses=[list(one.values())]
    for p,row in enumerate(rows):
        track=[pool.id((p,i)) for i in range(len(row)+1)]
        for c,(a,b) in zip(row,pairwise(track)):
            # one means at least one endpoint is this vertex; two means both.
            x,y=one[c],two[c]
            clauses.extend([[-a,x],[-b,x],[a,b,-x],[-y,a],[-y,b],[-a,-b,y]])
    # Incidence degree counts a loop twice, hence degrees sum to 2*alphabet.
    with ITotalizer(lits=[*one.values(),*two.values()],ubound=len(labels),top_id=pool.top) as total:
        with Solver(name='cadical195',bootstrap_with=clauses+total.cnf.clauses) as sat:
            low,high=0,len(labels)  # alternating track gives degree = alphabet
            tests=[]
            while high-low>1:
                mid=(low+high)//2
                sat.conf_budget(budget)
                result=sat.solve_limited(assumptions=[-total.rhs[mid]])
                tests.append([mid,result])
                if result is None:
                    break
                if result:
                    model=set(sat.get_model())
                    high=sum(x in model for x in [*one.values(),*two.values()])
                else:
                    low=mid
            bounds=dict(min_degree_bounds=[low+1,high],tests=tests)
    if enumerate_types:
        classes=set()
        with Solver(name='cadical195',bootstrap_with=clauses) as sat:
            while sat.solve():
                model=set(sat.get_model())
                counts=tuple(int(one[c] in model)+int(two[c] in model) for c in labels)
                degree=dict(zip(labels,counts))
                for row in rows:
                    positions={0,1}
                    for c in row:
                        positions={degree[c]-x for x in positions if degree[c]-x in (0,1)}
                    assert positions
                sat.add_clause([-v if v in model else v for v in [*one.values(),*two.values()]])
                classes.add(min(counts,tuple(2-v for v in counts)))
                if len(classes)>10000:
                    raise RuntimeError('enumeration cap')
        bounds['unordered_binary_charts']=[
            {'loops_a':[c for c,v in zip(labels,chart) if v==0],
             'loops_b':[c for c,v in zip(labels,chart) if v==2]}
            for chart in sorted(classes)]
    return bounds


def run():
    path=ROOT/'data/corpus.json'
    data=json.loads(path.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    # A walk on a triangle traversing its edges in known orientations.
    assert incidence([[0,1,2]*12,[1,0,2]*12],5000)['min_degree_bounds'][1]<=2
    rng=random.Random(1417)
    plants=[]
    for size in (5,8,13):
        pair_labels={}
        rows=[]
        for _ in range(9):
            vertices=rng.choices(range(size),k=116)
            rows.append([pair_labels.setdefault(tuple(sorted((a,b))),len(pair_labels))
                         for a,b in pairwise(vertices)])
        bound=incidence(rows,15000)
        assert bound['min_degree_bounds'][0]<=min(sum(edge.count(v) for edge in pair_labels)
                                                  for v in range(size))
        plants.append(bound)
    cases={name:incidence([row[start:] for row in data.values()],50000,True)
           for name,start in [('raw',0),('body',1)]}
    controls=Path(__file__).with_name('short_lag_resync_audit')/'controls.json'
    null=[incidence(list(c['full'].values()),50000)['min_degree_bounds']
          for c in json.loads(controls.read_bytes())]
    return dict(cases=cases,plants=plants,controls=null,coords='raw0 all panels, raw and body; retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path,controls,Path(__file__))})


if __name__=='__main__':
    r=run()
    print({k:(v['min_degree_bounds'],len(v['unordered_binary_charts'])) for k,v in r['cases'].items()})
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
