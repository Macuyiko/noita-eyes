import json,itertools
from pathlib import Path
from hashlib import sha256
from ortools.sat.python import cp_model
from west_affine_master_clock import forms

def solve(pairs,two,deleted,all_forms):
    model=cp_model.CpModel()
    x=[model.new_int_var(0,82,f'x{c}') for c in range(83)]
    model.add_all_different(x)
    for choices in all_forms:
        names=sorted(choices[0])
        model.add_allowed_assignments([x[c] for c in names],[tuple(f[c] for c in names) for f in choices])
    for t in range(39,71):
        if t in deleted:continue
        if t==39 or t-1 in deleted:delta=model.new_int_var(0,82,'phase')
        model.add(x[two[t+35]]==x[two[t]]+delta-83*model.new_bool_var('wrap'))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=20;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with Path(__file__).with_name('affine_master_pack_'+'_'.join(map(str,deleted))+'.log').open('w') as stream:
        solver.log_callback=stream.write;status=solver.solve(model)
    r=dict(deleted=deleted,status=solver.status_name(status),branches=solver.num_branches,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        y=[solver.value(v) for v in x]
        assert sorted(y)==list(range(83)) and all((76*y[w]+z)%83==y[e] for w,e,z in pairs)
        for t in range(40,71):
            if t not in deleted and t-1 not in deleted:
                assert (y[two[t+35]]-y[two[t]]-y[two[t+34]]+y[two[t-1]])%83==0
        r['master_positions']=y
    return r
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'affine_master_repeat_runs.json',here/'west_affine_master_clock.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full'];w,e,two=panels['W4'],panels['E5'],panels['E2']
    pairs=[(w[i+1+(i>=66)],e[i],int(i>=66)) for i in range(33,99)]
    groups=forms(83,pairs,76,0)
    out=[solve(pairs,two,m,groups) for m in json.loads(files[1].read_bytes())['surviving_minimum_patterns']]
    print([(r['deleted'],r['status']) for r in out])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Exact master permutation packing for the two seven-omission linear survivors. Checked constant displacement on each retained E2 run; no input-selected cut consistency asserted for survivors.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
