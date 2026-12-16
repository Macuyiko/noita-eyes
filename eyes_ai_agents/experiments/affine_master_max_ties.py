import json
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model
from west_affine_master_clock import forms
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'affine_master_pack_minimum.json',here/'affine_master_repeat_runs.json',here/'west_affine_master_clock.py',Path(__file__)]
p=json.loads(files[0].read_bytes())['full'];w,e,t=p['W4'],p['E5'],p['E2']
pairs=[(w[i+1+(i>=66)],e[i],int(i>=66)) for i in range(33,99)]
assert all(r['status']=='INFEASIBLE' for r in json.loads(files[1].read_bytes())['results'])
model=cp_model.CpModel()
x=[model.new_int_var(0,82,f'x{c}') for c in range(83)];model.add_all_different(x)
for choices in forms(83,pairs,76,0):
    names=sorted(choices[0])
    model.add_allowed_assignments([x[c] for c in names],[tuple(f[c] for c in names) for f in choices])
seen=set(t[39:71]+t[74:106])|{c for a,b,z in pairs for c in (a,b)}
free=sorted(set(range(83))-seen)
for a,b in zip(free,free[1:]):model.add(x[a]<x[b])
drops={};diffs={}
for i in range(39,71):
    drops[i]=model.new_bool_var('omit')
    diffs[i]=model.new_int_var(0,82,'difference')
    model.add(x[t[i+35]]==x[t[i]]+diffs[i]-83*model.new_bool_var('wrap'))
    if i>39:model.add(diffs[i]==diffs[i-1]).only_enforce_if([~drops[i],~drops[i-1]])
for a,b in json.loads(files[2].read_bytes())['disjoint_impossible_intervals']:
    model.add_bool_or([drops[i] for i in range(a,b)])
model.add(sum(drops.values())>=8)
model.minimize(sum(drops.values()))
solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=60
solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
with here.joinpath('affine_master_max_ties.log').open('w') as stream:
    solver.log_callback=stream.write;status=solver.solve(model)
r=dict(status=solver.status_name(status),bound=solver.best_objective_bound,branches=solver.num_branches,wall=solver.wall_time)
if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    y=[solver.value(v) for v in x];missing=[i for i in drops if solver.value(drops[i])]
    assert sorted(y)==list(range(83)) and all((76*y[a]+z)%83==y[b] for a,b,z in pairs)
    for i in range(40,71):
        if i not in missing and i-1 not in missing:
            assert (y[t[i+35]]-y[t[i]]-y[t[i+34]]+y[t[i-1]])%83==0
    r.update(master=y,missing=missing)
print(r['status'],r.get('missing'),r['bound'])
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=r,coords='Raw0. Minimize E2 omissions under West/East affine master and one free translation per unbroken equal-input run. Necessary projection only. 60s/16 workers; target exposed.',hashes={str(f.relative_to(here.parent)):sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
