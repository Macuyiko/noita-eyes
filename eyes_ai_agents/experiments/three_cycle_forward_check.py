"""Independent forward cell-value CP encoding for the four saturated layouts."""
import hashlib
import json
from pathlib import Path
from ortools.sat.python import cp_model
from three_cycle_saturated import ROOT,expand

def classify(rows,case):
    p,q,w,H=case;a,b=expand(p,q,w)
    model=cp_model.CpModel()
    allowed=[set(range(83)) for _ in range(83)]
    for eye in range(83):
        for row in rows:
            live=set(range(83))
            for y in reversed(row):
                if eye==y:live={i for i in live if not H>>i&1}
                live={i for i in range(83) if a[i] in live or b[i] in live}
                if eye==y:live={i for i in live if H>>i&1}
            allowed[eye].intersection_update(live)
    root=[model.new_int_var_from_domain(cp_model.Domain.from_values([c for c in range(83) if i in allowed[c]]),f'card{i}') for i in range(83)]
    model.add_all_different(root)
    heads=[i for i in range(83) if H>>i&1]
    flags=[model.new_bool_var('flag') for i in heads]
    for h,f in zip(heads,flags):
        if H>>a[h]&1:model.add(f==1)
        if H>>b[h]&1:model.add(f==0)
    A=[a.index(j) for j in range(83)];B=[b.index(j) for j in range(83)]
    for row in rows:
        deck=root
        for c in row:
            h=model.new_int_var(0,len(heads)-1,'read')
            move=model.new_bool_var('move')
            model.add_element(h,[deck[j] for j in heads],c)
            model.add_element(h,flags,move)
            updated=[deck[j] for j in A]
            for i in range(83):
                if A[i]!=B[i]:
                    z=model.new_int_var(0,82,'next')
                    model.add(z==deck[A[i]]).only_enforce_if(~move)
                    model.add(z==deck[B[i]]).only_enforce_if(move)
                    updated[i]=z
            deck=updated
    sol=cp_model.CpSolver()
    sol.parameters.max_time_in_seconds=45
    sol.parameters.num_search_workers=8
    st=sol.solve(model)
    return dict(status=sol.status_name(st),wall=sol.wall_time,branches=sol.num_branches,conflicts=sol.num_conflicts)

def main():
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_text())['full'].values())
    path=Path(__file__);first=path.with_name('three_cycle_fixed_classes.json')
    old=json.loads(first.read_text());out=[]
    for c,tests in zip(old['cases'],old['tests']):
        width=min(int(k) for k,v in tests.items() if v['status']=='False')
        r=classify([x[:width] for x in rows],c)
        out.append(r);print(width,r,flush=True)
    file=path.with_suffix('.json')
    file.write_text(json.dumps(dict(results=out,frame='N1920 raw0 minimal failing widths, full nine opening prefixes.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,first,source,path.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()

