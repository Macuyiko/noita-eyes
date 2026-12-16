import itertools,json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model
from west_affine_master_clock import forms

def solve(pairs,t,eligible,path):
    model=cp_model.CpModel()
    x=[model.new_int_var(0,82,f'position_{i}') for i in range(83)]
    model.add_all_different(x)
    for choices in forms(83,pairs,76,0):
        names=sorted(choices[0])
        model.add_allowed_assignments([x[c] for c in names],[[f[c] for c in names] for f in choices])
    free=sorted(set(range(83))-{c for a,b,z in pairs for c in (a,b)}-{t[i] for j in eligible for i in (j,j+35)})
    for a,b in zip(free,free[1:]):model.add(x[a]<x[b])
    keep={i:model.new_bool_var('keep') for i in eligible}
    for i in eligible:
        if i+1 not in keep:continue
        # The signed spacing between the two read slots agrees modulo 83
        # before and after a matched input. Difference of differences is
        # in [-164,164], so exactly three multiples of 83 are possible.
        expr=x[t[i+35]]-x[t[i]]-x[t[i+36]]+x[t[i+1]]
        model.add_linear_expression_in_domain(expr,cp_model.Domain.from_values([-83,0,83])).only_enforce_if([keep[i],keep[i+1]])
    model.maximize(sum(keep.values()))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=60;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with path.open('w') as stream:
        solver.log_callback=stream.write;status=solver.solve(model)
    r=dict(status=solver.status_name(status),bound=solver.best_objective_bound,branches=solver.num_branches,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        y=[solver.value(v) for v in x]
        missing=[i for i in eligible if not solver.value(keep[i])]
        assert sorted(y)==list(range(83)) and all((76*y[a]+z)%83==y[b] for a,b,z in pairs)
        for i in eligible:
            if i+1 in keep and i not in missing and i+1 not in missing:
                assert (y[t[i+35]]-y[t[i]]-y[t[i+36]]+y[t[i+1]])%83==0
        r.update(master=y,missing=missing,kept=len(eligible)-len(missing))
    return r
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'affine_master_two_cut_obstruction.json',here/'west_affine_master_clock.py',Path(__file__)]
    p=json.loads(files[0].read_bytes())['full'];w,e,t=p['W4'],p['E5'],p['E2']
    pairs=[(w[i+1+(i>=66)],e[i],int(i>=66)) for i in range(33,99)]
    freq=Counter(t[39:71]);sets={'all':list(range(39,71)),'repeated':[i for i in range(39,71) if freq[t[i]]>1]}
    results={k:solve(pairs,t,v,here/f'affine_master_budget_{k}.log') for k,v in sets.items()}
    f={int(k):v for k,v in json.loads(files[1].read_bytes())['fixed_master_coordinates'].items()}
    assert (t[45],t[80],t[47],t[82])==(6,41,64,57)
    assert (f[6]+f[57]-f[64])%83==f[18] and 41!=18
    print([(k,r['status'],r.get('kept'),r.get('missing')) for k,r in results.items()])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,sets=sets,coords='Raw0. Direct exact adjacent-run displacement constraints, all distinct master slots, no lower bound supplied. Weak policy permits all unselected starts to break phase; no constraints across those breaks. Satisfying master layouts witness this necessary projection only.',hashes={str(f.relative_to(here.parent)):sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
