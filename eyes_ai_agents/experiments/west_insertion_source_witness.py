import json
from hashlib import sha256
from pathlib import Path
from ortools.sat.python import cp_model

def search(e,w):
    model=cp_model.CpModel()
    h=[model.new_int_var(0,82,f'head_{i}') for i in range(len(e))]
    extra=model.new_int_var(0,82,'extra')
    west=h[:33]+[extra]+h[33:]
    model.add(h[0]==0)
    for row,tape in ((e,h),(w,west)):
        orig={c:model.new_int_var(0,82,'origin') for c in set(row)}
        model.add_all_different(list(orig.values()))
        for t,(c,head) in enumerate(zip(row,tape)):
            model.add_modulo_equality(head,orig[c]+t,83)
    allowed=[model.new_bool_var(f'use_{i}') for i in range(83)]
    for i in range(83):model.add(allowed[i]+allowed[(i+1)%83]<=1)
    model.add(sum(allowed)<=37)
    for head in [*h,extra]:
        model.add_element(head,allowed,1)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=60
    solver.parameters.num_search_workers=16
    solver.parameters.log_search_progress=True
    with Path(__file__).with_suffix('.log').open('w',encoding='utf8') as stream:
        solver.parameters.log_to_stdout=False
        solver.log_callback=stream.write
        status=solver.solve(model)
    r=dict(status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        ht=list(map(solver.value,h));ex=solver.value(extra)
        r.update(heads=ht,extra=ex,roots=[],used=len(set(ht+[ex])))
        assert not any((p+1)%83 in set(ht+[ex]) for p in set(ht+[ex]))
        for row,tape in ((e,ht),(w,ht[:33]+[ex]+ht[33:])):
            fixed={(p-t)%83:c for t,(c,p) in enumerate(zip(row,tape))}
            assert len(fixed)==len(set(fixed.values()))==len(set(row))
            rest=iter(sorted(set(range(83))-set(row)))
            deck=[fixed[p] if p in fixed else next(rest) for p in range(83)]
            r['roots'].append(deck.copy())
            for c,p in zip(row,tape):
                assert deck[p]==c
                deck=deck[-1:]+deck[:-1]
    return r
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    r=search(panels['E5'][33:99],panels['W4'][34:101])
    print({k:v for k,v in r.items() if k not in ('roots','heads')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=r,coords='E5 raw[33:99), W4 raw[34:101); shared 66 anonymous heads plus independent inserted head at W4 raw67. One fixed right rotation each step; private starting decks, at most 37 readable positions with universal no doubles. 60 seconds, 16 workers; target exposed. Physical replay if feasible.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
