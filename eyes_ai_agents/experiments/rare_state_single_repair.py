"""Full-corpus deterministic routing for one-bit repairs of the East4/East5 obstruction."""
from itertools import combinations
from pathlib import Path
import hashlib,json
from pysat.formula import IDPool
from pysat.solvers import Solver
from rare_state_e2_refit import here,source,charts,rows
rec=next(r for r in json.loads(charts.read_bytes())["results"] if r["index"]==25)
dom=[{s for s,row in enumerate(rec["table"]["table"]) if str(c) in row} for c in range(83)]
def options(d,n,i):
    row=rows[n]
    return ({rec["table"]["root"]} if i==0 else set(range(6))-d[row[i-1]]) & (d[row[i]] if i<len(row) else set(range(6)))
def fits(d,windows):
    # Distinct states throughout different-output copies of a common reversible word.
    return all(any(s!=t for s in options(d,a,i+h) for t in options(d,b,j+h)) for a,i,b,j,L in windows for h in range(L+1))
def route(d,windows):
    ids=IDPool()
    with Solver(name="cadical195") as solver:
        def one(xs):
            solver.add_clause(xs)
            for x,y in combinations(xs,2):solver.add_clause([-x,-y])
        for c in range(83):
            for s in d[c]:one([ids.id((c,s,t)) for t in set(range(6))-d[c]])
        for n,row in rows.items():
            for i in range(len(row)+1):
                one([ids.id((n,i,s)) for s in options(d,n,i)])
            for i,c in enumerate(row):
                for s in options(d,n,i):
                    for t in set(range(6))-d[c]:
                        clause=[-ids.id((n,i,s)),-ids.id((c,s,t))]
                        if t in options(d,n,i+1):clause.append(ids.id((n,i+1,t)))
                        solver.add_clause(clause)
        for a,i,b,j,L in windows:
            for h in range(L+1):
                for s in options(d,a,i+h)&options(d,b,j+h):
                    solver.add_clause([-ids.id((a,i+h,s)),-ids.id((b,j+h,s))])
        return solver.solve()
east2=('E2',39,'E2',74,32)
windows=[('E4',57,'E5',58,33),('E4',68,'E5',69,30)]
assert route(dom,[east2])
result=[]
for selection in [[windows[0]],[windows[1]],windows]:
    tests=[]
    for c in range(83):
        for s in range(6):
            d=[g.copy() for g in dom]
            d[c]^={s}
            w=[east2]+selection
            if fits(d,w):
                tests.append(dict(edit=[c,s],routed=route(d,w)))
    result.append(dict(windows=selection,tests=tests))
    print(len(tests),sum(t['routed'] for t in tests))
(here/'rare_state_single_repair.json').write_text(json.dumps(dict(results=result,coords='raw0 all nine; 498 single membership flips each',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,charts,Path(__file__))})))
