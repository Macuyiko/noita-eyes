import itertools,json,hashlib
from pathlib import Path
from pysat.solvers import Solver
from guard_layout_core import here,build,panels,coverage,back,arc
prior=here/"guard_layout_core.json"
def shrink():
    old=json.loads(prior.read_bytes())
    # Choose the negative and smallest positive cores, then try removing
    # assumptions in descending coverage gain. Timeouts keep the assumption.
    chosen=[min((c["lits"] for c in old["cores"] if min(c["lits"])>0),key=len),
            min((c["lits"] for c in old["cores"] if max(c["lits"])<0),key=len)]
    cls,h=build(panels)
    result=[]
    with Solver(name="cadical195",bootstrap_with=cls) as solver:
        for original in chosen:
            core=original.copy();tried=set();logs=[]
            while set(core)-tried:
                def priority(p):return coverage([v for v in core if v!=p])[37]
                p=max(set(core)-tried,key=priority)
                solver.conf_budget(3000)
                status=solver.solve_limited(assumptions=[v for v in core if v!=p])
                logs.append([p,status])
                tried.add(p)
                if status is False:core=solver.get_core() or []
            print(core,coverage(core)[37],logs,flush=True)
            result.append(dict(lits=core,removals=logs,coverage=coverage(core)))
    a,b=[r["lits"] for r in result]
    count=[x+y-z for x,y,z in zip(coverage(a),coverage(b),coverage(set(a+b)))]
    (here/"guard_layout_short.json").write_text(json.dumps(dict(cores=result,union=count,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,Path(__file__),here/"guard_layout_core.py",back.src)}),indent=2))
if __name__=="__main__":shrink()
