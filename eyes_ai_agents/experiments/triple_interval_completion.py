"""Minimize the number of contiguous read intervals for a frozen fitted tape."""
from pathlib import Path
import hashlib,json
from ortools.sat.python import cp_model
here=Path(__file__).resolve().parent
source=here/'triple_binary_one_trigger.json';key=json.loads(source.read_bytes())['key']
heads=set(sum(key['heads'],[]));trigger,=key['B_heads'];swaps={int(a):b for a,b in key['swap_map'].items()}
assert trigger not in swaps
def run(s):
    model=cp_model.CpModel()
    enabled=[model.new_bool_var('') for _ in range(83)]
    start=[model.new_bool_var('') for _ in range(83)]
    for i in range(83):
        model.add(enabled[i]+enabled[(i+s)%83]<=1)
        model.add(start[i]>=enabled[i]-enabled[i-1])
    for i in heads:model.add(enabled[i*s%83]==1)
    model.minimize(sum(start))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=10;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (here/'triple_interval_completion.log').open('a') as log:
        solver.log_callback=log.write
        status=solver.solve(model)
        log.write(solver.response_stats())
    assert status==cp_model.OPTIMAL
    allowed=[i for i in range(83) if solver.value(enabled[i])]
    return dict(s=s,intervals=int(solver.objective_value),allowed=allowed)
if __name__=='__main__':
    (here/'triple_interval_completion.log').write_text('')
    res=[run(s) for s in range(1,42)]
    best=min(res,key=lambda r:(r['intervals'],len(r['allowed'])))
    print(best)
    (here/'triple_interval_completion.json').write_text(json.dumps(dict(results=res,coords='N1449 local fit; frozen physical heads; affine coordinate relabeling and arbitrary unused allowed positions',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})))
