"""Audit the transition from raw35 to raw36 with independent prefix counts."""
import hashlib
import itertools
import json
from pathlib import Path
from collections import Counter,defaultdict
from ortools.sat.python import cp_model
from repeat_supported_squares import closure,edge,rows,wins,src,prior
here=Path(__file__).parent
def run():
    ties=[]
    for i,(p,t,q,s,n) in enumerate(wins):
        w=rows[p][t:t+n];ties.extend((c,rows[q][s+j]) for j,c in enumerate(w) if w.count(c)>1)
    group=closure(ties);m=cp_model.CpModel()
    b={group(c):m.new_bool_var("") for c in sorted({group(c) for r in rows.values() for c in r})}
    m.add(b[group(0)]==0)
    active={p:m.new_bool_var(p) for p in rows};obs=defaultdict(list)
    for p,r in rows.items():
        rank=0
        for t,c in enumerate(r[1:37],1):
            # For this event use the number of earlier reads on its own bank.
            own=m.new_int_var(0,t-1,"")
            m.add(own==rank).only_enforce_if(b[group(c)])
            m.add(own==t-1-rank).only_enforce_if(b[group(c)].Not())
            obs[c].append((own,(p,) if t==36 else ()))
            nxt=m.new_int_var(0,t,"")
            m.add(nxt==rank+b[group(c)])
            rank=nxt
    for series in obs.values():
        for (u,p),(v,q) in itertools.combinations(series,2):
            for d in (-1,1):m.add(u!=v+d).only_enforce_if([active[k] for k in set(p+q)])
    def test(names):
        m.clear_assumptions();m.add_assumptions([v if p in names else v.Not() for p,v in active.items()])
        sol=cp_model.CpSolver();sol.parameters.num_search_workers=8;sol.parameters.max_time_in_seconds=20
        status=sol.solve(m)
        ans=dict(panels=sorted(names),status=sol.status_name(status),branches=sol.num_branches)
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            bank={c for c in range(83) if sol.value(b[group(c)])}
            for h in (bank,set(range(83))-bank):
                reads=[[c for c in r[1:36+int(p in names)] if c in h] for p,r in rows.items()]
                for u,v in itertools.product(reads,repeat=2):assert all(a!=b for a,b in zip(u,v[1:]))
            ans["bank1"]=sorted(bank)
        return ans
    names=set(rows);out=[]
    for p in rows:
        rec=test({p});out.append(rec)
        print("single",p,rec["status"],flush=True)
    for p in rows:
        trial=names-{p};rec=test(trial);out.append(rec)
        if rec["status"]=="INFEASIBLE":names=trial
    for p in sorted(names):
        rec=test(names-{p});out.append(rec)
    return dict(records=out,necessary_subset=sorted(names))
if __name__=="__main__":
    result=run();print("subset",result["necessary_subset"])
    path=Path(__file__);files=(src,prior,path,here/"repeat_supported_squares.py")
    path.with_suffix(".json").write_text(json.dumps(dict(**result,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files})))
