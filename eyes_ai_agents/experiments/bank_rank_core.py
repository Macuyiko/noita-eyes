"""SAT for short projected-rank equations. A selector identifies each source event."""
import hashlib
import itertools
import json
from collections import defaultdict,Counter
from pathlib import Path
from pysat.solvers import Solver
from bank_rank_conflicts import conflicts,plant
from repeat_supported_squares import closure,edge,rows,wins,src,prior
here=Path(__file__).parent
def run(ds,links,max_support,prefix,budget=150000):
    group=closure([(ds[p][i],ds[q][j]) for (p,i),(q,j) in links])
    constraints={}
    for (c,d),ev in conflicts(ds,prefix).items():
        co=Counter()
        for k,v in d:co[group(k)]+=v
        target=group(c);const=co.pop(target,0)
        terms=tuple(sorted((k,v) for k,v in co.items() if v))
        if len(terms)<=max_support:
            key=(target,const,terms)
            constraints.setdefault(key,dict(c=c,event=ev,diff=d))
    with Solver(name="cadical195") as sat:
        top=85;same={};gates={};infos={}
        one=84;sat.add_clause([one])
        def eqclass(a,b):
            nonlocal top
            k=tuple(sorted((a,b)))
            if k not in same:
                top+=1;y=top;x=a+1;z=b+1
                for cl in [[-y,-x,z],[-y,x,-z],[y,x,z],[y,-x,-z]]:sat.add_clause(cl)
                same[k]=y
            return same[k]
        def ite(x,high,low):
            nonlocal top
            if high==low:return high
            if high==one and low==-one:return x
            if high==-one and low==one:return -x
            key=(x,high,low)
            if key not in gates:
                top+=1;y=top
                for cl in [[-x,-high,y],[-x,high,-y],[x,-low,y],[x,low,-y]]:sat.add_clause(cl)
                gates[key]=y
            return gates[key]
        for (c,const,terms),detail in constraints.items():
            term=[(eqclass(c,k),v) for k,v in terms];memo={}
            def gen(i,value):
                if i==len(term):return -one if abs(value)==1 else one
                if (i,value) not in memo:
                    x,k=term[i];memo[i,value]=ite(x,gen(i+1,value+k),gen(i+1,value))
                return memo[i,value]
            allowed=gen(0,const);top+=1
            infos[top]=detail;sat.add_clause([-top,allowed])
        assumptions=list(infos);sat.conf_budget(budget)
        result=sat.solve_limited(assumptions=assumptions)
        rec=dict(result=str(result),constraints=len(infos),clauses=sat.nof_clauses(),support=max_support,prefix=prefix)
        if result is False:
            core=sat.get_core() or []
            for v in core.copy():
                trial=[x for x in core if x!=v]
                sat.conf_budget(3000)
                if sat.solve_limited(assumptions=trial) is False:core=trial
            rec["core"]=[infos[v] for v in core]
        elif result:
            model=set(sat.get_model())
            assignment={c:group(c)+1 in model for row in ds.values() for c in row[1:]}
            for detail in infos.values():
                c=detail["c"];assert abs(sum(v for k,v in detail["diff"] if assignment[k]==assignment[c]))!=1
            rec["bank1"]=[c for c in sorted(assignment) if assignment[c]]
        return rec
if __name__=="__main__":
    links=[]
    for i,(p,t,q,s,n) in enumerate(wins):
        w=rows[p][t:t+n];links+= [edge(i,j) for j,c in enumerate(w) if w.count(c)>1]
    result=[];controls=[]
    for seed in range(16990,16994):
        ds,known,h=plant(seed);r=run(ds,[],4,40);assert r["result"]=="True";controls.append(h)
    for name,l in (("weak",links),("none",[])):
        for k in (3,5,8,12,16,24):
            r=run(rows,l,k,137);result.append(dict(policy=name,**r))
            print(name,k,r["result"],len(r.get("core",[])),flush=True)
            if r["result"]=="False":break
    path=Path(__file__)
    path.with_suffix(".json").write_text(json.dumps(dict(records=result,control_hashes=controls,scope="Full body rank conflicts, varying sparse support budget, with/without repeated head ties only. No N1697 disputed tie or orbit-separation restriction. Nonempty ring requirement relaxed.",hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,src,prior,here/"bank_rank_conflicts.py",here/"repeat_supported_squares.py")})))
