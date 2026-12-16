import json
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model
from west_affine_master_clock import forms


def pack(groups, t, starts):
    model = cp_model.CpModel()
    cards = sorted({c for group in groups for c in group[0]} |
                   {t[i+j] for i in starts for j in (0,1,35,36)})
    x = {c:model.new_int_var(0,82,f'x{c}') for c in cards}
    model.add_all_different(list(x.values()))
    for group in groups:
        names = sorted(group[0])
        model.add_allowed_assignments([x[c] for c in names],[[f[c] for c in names] for f in group])
    for i in starts:
        expr=x[t[i+35]]-x[t[i]]-x[t[i+36]]+x[t[i+1]]
        model.add_linear_expression_in_domain(expr,cp_model.Domain.from_values([-83,0,83]))
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=16
    s.parameters.max_time_in_seconds=2
    if s.solve(model) not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return None
    vacant=iter(sorted(set(range(83))-{s.value(v) for v in x.values()}))
    return [s.value(x[c]) if c in x else next(vacant) for c in range(83)]


if __name__=='__main__':
    source = Path('data/corpus.json')
    screen = Path('experiments/affine_master_one_west_break.json')
    d=json.loads(screen.read_bytes())
    p=json.loads(source.read_bytes())['full']
    e,w,t=(p[k] for k in ('E5','W4','E2'))
    proved={}
    for skip,a in d['surviving']:
        if skip in proved or a==1:continue
        for jump,change in [(0,1)]+[(1,k) for k in range(83)]:
            pairs=[(w[i+1+(i>=66)],e[i],jump*(i>=66)+change*(i>skip)) for i in range(33,99) if i!=skip]
            groups=forms(83,pairs,a,0)
            if groups is None:continue
            y=pack(groups,t,d['e2_adjacencies'])
            if y is None:continue
            assert sorted(y)==list(range(83))
            assert all((a*y[v]+z-y[u])%83==0 for v,u,z in pairs)
            assert all((y[t[i+35]]-y[t[i]]-y[t[i+36]]+y[t[i+1]])%83==0 for i in d['e2_adjacencies'])
            proved[skip]=dict(stride=a,insertion=jump,mismatch=change,master=y)
            print(skip,a,jump,change,flush=True)
            break
    out=dict(witnesses=proved,scope=d['coordinates'],hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (source,screen,Path(__file__),Path(__file__).with_name('west_affine_master_clock.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
