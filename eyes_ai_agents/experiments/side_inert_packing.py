"""Pack disjoint untouched cycles into one setup of at most five disjoint transpositions."""
from ortools.sat.python import cp_model
from guard_crosslag_cover import minimize
from side_inert_cycles import ROOT, compatibility
from pathlib import Path
import hashlib
import json


def pack(sides,n,lengths,budget,total):
    model=cp_model.CpModel()
    edges={}
    def setup(i,j):
        edge=tuple(sorted((i,j)))
        if edge not in edges:
            edges[edge]=model.new_bool_var(f'setup_{edge}')
        return edges[edge]
    east=[[] for _ in range(n)]
    west=[[] for _ in range(n)]
    cycles=[]
    for m in lengths:
        times=[[[t%m for row in side for t,v in enumerate(row) if v==c] for c in range(n)] for side in sides]
        # All maximal independent head masks, up to cyclic rotation.
        masks=[]
        for mask in range(1,1<<m):
            lim=(1<<m)-1
            right=((mask<<1)&lim)|(mask>>(m-1))
            left=(mask>>1)|((mask&1)<<(m-1))
            if mask&right or mask|right|left!=lim:continue
            if min(((mask<<r)|(mask>>(m-r)))&lim for r in range(m))==mask:
                masks.append(mask)
        for mask in masks:
            for copy in range(total//m):
                used=model.new_bool_var('cycle')
                cycles.append((m,mask,used))
                for slot in range(m):
                    allowed=[[c for c,ts in enumerate(side) if all(mask & (1<<((slot+t)%m)) for t in ts)] for side in times]
                    assignments=[]
                    for i in allowed[0]:
                        for j in allowed[1]:
                            a=model.new_bool_var('assign')
                            assignments.append(a)
                            model.add_implication(a,setup(i,j))
                            east[i].append(a)
                            west[j].append(a)
                    model.add(sum(assignments)==used)
    for i in range(n):
        model.add_at_most_one(east[i])
        model.add_at_most_one(west[i])
        model.add_at_most_one(v for pair,v in edges.items() if i in pair)
    model.add(sum(v for (i,j),v in edges.items() if i!=j)<=budget)
    model.maximize(sum(m*u for m,mask,u in cycles))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    assert solver.solve(model)==cp_model.OPTIMAL
    return dict(maximum=int(solver.objective_value),cycles=[(m,mask) for m,mask,u in cycles if solver.value(u)])


if __name__=='__main__':
    source=Path(__file__).with_name('side_inert_cycles.json')
    bounds=json.loads(source.read_text())['bounds']
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    # Two full physical clocks with alternating readable positions, one setup swap.
    small=[[[0,1,0,1],[2,3,2,3]],[[1,0,1,0],[2,3,2,3]]]
    assert pack(small,4,[2],1,4)['maximum']==4
    result={}
    for start in (0,1):
        sides=[[r[start:] for name,r in rows.items() if name.startswith(side)] for side in 'EW']
        lengths=[int(m) for m,b in bounds[str(start)].items() if b['fiveUpper']>=int(m)]
        matrices=[compatibility(*sides,83,m) for m in lengths]
        costs=[[int(not any(a[i][j] for a in matrices)) for j in range(83)] for i in range(83)]
        missing,_=minimize(costs,5)
        result[start]=dict(lengths=lengths,unionUpper=83-missing,**pack(sides,83,lengths,5,83-missing))
    result['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))}
    print(result)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
