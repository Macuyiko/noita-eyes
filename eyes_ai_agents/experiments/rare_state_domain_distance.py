"""Minimum edits to allowed emitting states for local pair/triple state separation."""
from itertools import permutations
from pathlib import Path
import hashlib,json
from rare_state_repeat_bounds import rows,src,charts,here
base=next(r for r in json.loads(charts.read_bytes())['results'] if r['index']==25)
initial=tuple(sum(1<<s for s,row in enumerate(base['table']['table']) if str(c) in row) for c in range(83))
def context(n,i):
    return tuple(rows[n][i-1:i+1])
def demands(ew,west):
    # Singletons include entry reset shared by all nine panels.
    required={((None,r[0]),) for r in rows.values()}
    required.update((tuple(r[j-1:j+1]),) for r in rows.values() for j in range(1,len(r)))
    required|={tuple([context('E2',39+j),context('E2',74+j)]) for j in range(33)}
    if ew:
        required.update((context('E4',i),context('E5',i+1)) for i in range(57,99))
    if west:
        required.update((context('E4',i),context('W4',i+3)) for i in range(68,103))
    if ew and west:
        required.update((context('E4',i),context('E5',i+1),context('W4',i+3)) for i in range(68,99))
    return sorted(required,key=lambda g:(-len(g),str(g)))
from ortools.sat.python import cp_model
def search(required,name):
    model=cp_model.CpModel()
    member={(c,s):model.new_bool_var("") for c in range(83) for s in range(6)}
    for group in required:
        cols=[[] for _ in range(6)]
        for prev,c in group:
            vs=[]
            for s in range(6):
                if prev is None and s!=base['table']['root']:continue
                v=model.new_bool_var("")
                model.add_implication(v,member[c,s])
                if prev is not None:model.add_implication(v,member[prev,s].Not())
                cols[s].append(v)
                vs.append(v)
            model.add_exactly_one(vs)
        for col in cols:
            if len(col)>1:model.add_at_most_one(col)
    model.minimize(sum(v.Not() if initial[c]>>s&1 else v for (c,s),v in member.items()))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=60
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (here/f"rare_state_domain_distance_{name}.log").open("w") as f:
        solver.log_callback=f.write
        status=solver.solve(model)
        f.write(solver.response_stats())
    res=dict(status=solver.status_name(status),lower=solver.best_objective_bound)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        res['repair']=[(c,s) for (c,s),v in member.items() if solver.value(v)!=initial[c]>>s&1]
    return res
results={}
for name,ew,west in [('E2',False,False),('E2_E45',True,False),('E2_E4W4',False,True),('all',True,True)]:
    results[name]=search(demands(ew,west),name)
    print(name,results[name],flush=True)
(here/'rare_state_domain_distance.json').write_text(json.dumps(dict(results=results,coords='raw0; observed six-state chart index25, local separation only',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,charts,Path(__file__),here/'rare_state_repeat_bounds.py')})))
