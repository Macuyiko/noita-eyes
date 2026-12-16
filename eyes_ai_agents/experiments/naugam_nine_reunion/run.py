"""Lift the two-panel virtual reset construction with seven physical six-cell openings."""
import importlib.util
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=ROOT/'experiments/naugam_ordinary_reunion'
spec=importlib.util.spec_from_file_location('reunion',PREV/'run.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

def fit(name,targets):
    rows=[r[1:50] for r in targets[:2]]
    model,positions,_=old.old.model(rows,None)
    for c in sorted({v for r in targets for v in r}):
        if c not in positions:
            positions[c]=model.new_int_var(0,82,f'extra_{c}')
    model.add_all_different(list(positions.values()))
    def plus(x,d,label):
        v=model.new_int_var(0,82,label)
        model.add_modulo_equality(v,x+d,83)
        return v
    for panel,row in enumerate(targets[:2]):
        H=row[0]
        assert H not in row[1:]
        x=positions[H]
        model.add_linear_constraint(x,8,48)
        y=plus(x,33,f'passive_{panel}')
        for c in set(row[1:]):
            model.add(y!=positions[c])
    for panel,row in enumerate(targets[2:]):
        # positions denote the common physical root after a rotation alone.
        tracked={c:plus(positions[c],75,f'orig_{panel}_{c}') for c in set(row)}
        for t,c in enumerate(row):
            h=tracked[c]
            model.add(h<=40)
            if t+1==len(row):
                break
            j=plus(h,33,f'partner_{panel}_{t}')
            nxt={}
            for z in set(row[t+1:]):
                if z==c:
                    nxt[z]=plus(j,8,f'active_{panel}_{t}')
                    continue
                x=tracked[z]
                hit=model.new_bool_var(f'hit_{panel}_{t}_{z}')
                model.add(x==j).only_enforce_if(hit)
                model.add(x!=j).only_enforce_if(~hit)
                v=model.new_int_var(0,82,f'pre_{panel}_{t}_{z}')
                model.add(v==h).only_enforce_if(hit)
                model.add(v==x).only_enforce_if(~hit)
                nxt[z]=plus(v,8,f'post_{panel}_{t}_{z}')
            tracked=nxt
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=120
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w') as f:
        solver.log_callback=f.write
        status=solver.solve(model)
    rec=dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches,targets=targets)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        virtual=[None]*83
        for c,x in positions.items():
            virtual[solver.value(x)]=c
        unused=iter(sorted(set(range(83))-positions.keys()))
        virtual=[next(unused) if v is None else v for v in virtual]
        key=virtual[8:]+virtual[:8]
        decoded=[old.decode(key,r) for r in targets]
        assert all(err is None for _,_,err in decoded)
        words=[x[0] for x in decoded]
        assert words[0][37:50]==words[1][37:50]
        rec.update(key=key,key_sha256=hashlib.sha256(bytes(key)).hexdigest(),words=words)
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2))
    print(name,rec['status'],rec['seconds'],flush=True)
    return rec

def main():
    data=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,data.values()))==1036
    prior=json.loads((PREV/'control.json').read_text())
    control=[[h]+r for h,r in zip(prior['headers'],prior['rows'])]
    import random
    rng=random.Random(1009)
    heads=[i for i in range(41) if prior['key'][i] not in prior['headers']]
    extra=rng.sample(heads,7)
    # Match the shared body-input layout of the actual six-cell openings.
    a,b=([rng.randrange(41) for _ in range(3)] for _ in range(2))
    for i,h in enumerate(extra):
        word=[h]+prior['inputs'][0][1:3]+(a if i==0 else b)
        deck=prior['key'].copy()
        out=[]
        for v in word:
            out.append(deck[v])
            j=(v+33)%83
            deck[v],deck[j]=deck[j],deck[v]
            deck=deck[-8:]+deck[:-8]
        control.append(out)
    result=fit('control',control)
    if 'key' in result:
        rows=[r[:50 if i<2 else 6] for i,r in enumerate(data.values())]
        target=fit('actual',rows)
        if 'key' in target:
            ext=[(len(w),err) for r in data.values() for w,_,err in [old.decode(target['key'],r)]]
            (HERE/'extension.json').write_text(json.dumps(ext))
if __name__=='__main__':
    main()
