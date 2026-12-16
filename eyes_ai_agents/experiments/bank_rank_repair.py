"""Minimum repeat-anchor ring disagreements at the first infeasible prefix."""
import hashlib
import itertools
import json
from collections import defaultdict,Counter
from pathlib import Path
from ortools.sat.python import cp_model
from repeat_supported_squares import closure,edge,rows,wins,src,prior
here=Path(__file__).parent
def run():
    links=set()
    for i,(p,t,q,s,n) in enumerate(wins):
        w=rows[p][t:t+n];links.update(edge(i,k) for k,c in enumerate(w) if w.count(c)>1)
    pairs=defaultdict(list)
    for (p,t),(q,s) in sorted(links):
        a,b=sorted((rows[p][t],rows[q][s]))
        if a!=b:pairs[a,b].append(((p,t),(q,s)))
    m=cp_model.CpModel();bit=[m.new_bool_var("") for c in range(83)];m.add(bit[0]==0)
    obs=defaultdict(list)
    for p,r in rows.items():
        rank=0
        for t,c in enumerate(r[1:37],1):
            own=m.new_int_var(0,t-1,"")
            m.add(own==rank).only_enforce_if(bit[c]);m.add(own==t-1-rank).only_enforce_if(bit[c].Not())
            obs[c].append(own);nxt=m.new_int_var(0,t,"");m.add(nxt==rank+bit[c]);rank=nxt
    for series in obs.values():
        for u,v in itertools.combinations(series,2):
            for d in (-1,1):m.add(u!=v+d)
    cut={}
    for (a,b),where in pairs.items():
        flag=m.new_bool_var("");m.add(bit[a]!=bit[b]).only_enforce_if(flag);m.add(bit[a]==bit[b]).only_enforce_if(flag.Not())
        cut[a,b]=flag
    assert min(map(len,pairs.values()))==2
    m.add(sum(len(pairs[k])*v for k,v in cut.items())<=2)
    sol=cp_model.CpSolver();sol.parameters.num_search_workers=8;sol.parameters.max_time_in_seconds=60
    result=[]
    while True:
        status=sol.solve(m)
        print(sol.status_name(status),sol.num_branches,flush=True)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        diff=[k for k,y in cut.items() if sol.value(y)];assert len(diff)==1 and len(pairs[diff[0]])==2
        k=diff[0];bank={i for i in range(83) if sol.value(bit[i])}
        for h in (bank,set(range(83))-bank):
            streams=[[c for c in r[1:37] if c in h] for r in rows.values()]
            for a,b in itertools.product(streams,repeat=2):assert all(x!=y for x,y in zip(a,b[1:]))
        result.append(dict(broken=k,cells=pairs[k],bank1=sorted(bank)))
        m.add(cut[k]==0)
    return dict(records=result,last_status=sol.status_name(status),links=len(links),pairs=len(pairs))
if __name__=="__main__":
    result=run();print([r["broken"] for r in result["records"]])
    files=(Path(__file__),src,prior,here/"repeat_supported_squares.py")
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(**result,scope="All nine body prefixes raw1..36 inclusive. Counts aligned cell pairs once, without multiplicity across named windows. A class disagreement entails a plaintext disagreement; passing cannot certify a physical key.",hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files})))
