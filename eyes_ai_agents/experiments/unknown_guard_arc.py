import hashlib,json
from pathlib import Path
from itertools import combinations
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
def make(start,gap,length=160):
    pool=IDPool()
    heads=[pool.id() for _ in range(83)]
    roots=[[pool.id() for _ in heads] for x in heads]
    cnf=[]
    for group in [*roots,*zip(*roots)]:
        cnf.extend(CardEnc.equals(list(group),bound=1,vpool=pool).clauses)
    for i in range(83):
        dest={(i-1)%83}
        if i==0:dest.add((gap-1)%83)
        if i==gap:dest.add(82)
        cnf.append([-heads[i]]+[-heads[k] for k in sorted(dest)])
    times=[set() for _ in heads]
    for v in rows.values():
        for t,x in enumerate(v[start:start+length]):times[x].add(t)
    for x,ts in enumerate(times):
        for i,p in enumerate(roots[x]):
            cnf.extend([-p,heads[(i-t)%83]] for t in ts if t<=min(i,(i-gap)%83))
    return cnf,heads,roots
def probe(start,gap):
    cls,h,r=make(start,gap)
    with Solver(name="cadical195",bootstrap_with=cls) as solver:
        solver.conf_budget(300000)
        ok=solver.solve_limited()
        rec=dict(start=start,gap=gap,status=ok,stats=solver.accum_stats())
        if ok:
            model=set(solver.get_model())
            rec.update(heads=[i for i,p in enumerate(h) if p in model],root_slots=[next(i for i,v in enumerate(row) if v in model) for row in r])
        print(start,gap,ok,rec["stats"]["conflicts"],flush=True)
        return rec
if __name__=="__main__":
    result=[probe(s,2) for s in (0,1)]
    (here/"unknown_guard_arc.json").write_text(json.dumps(dict(results=result,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
