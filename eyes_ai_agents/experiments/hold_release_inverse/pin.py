import json
from pathlib import Path

from ortools.sat.python import cp_model
from run import HERE,build,sha,object_hash,save

source=json.loads((HERE/'source_631000.json').read_bytes())
training=json.loads((HERE/'input_631000.json').read_bytes())
equality_pairs=[(tuple(a),tuple(b)) for a,b in training['equalities']]
model,origin,inputs,counts=build(training['rows'],83,37,equality_pairs)
q={c:i for i,c in enumerate(source['initial'])}
for c,v in enumerate(origin):
    model.add(v==q[c])
for (p,t),v in inputs.items():
    model.add(v==source['codes'][p][t])
solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
solver.parameters.max_time_in_seconds=30;solver.parameters.random_seed=631
status=solver.solve(model)
out=dict(scope='Post-failure supplied train key+inputs only, not recovery',
         status=solver.status_name(status),wall_seconds=solver.wall_time,
         counts=counts,wall_limit=30,workers=1,seed=631,
         key_sha256=object_hash(source['initial']),
         hashes={p.name:sha(p) for p in [HERE/'source_631000.json',HERE/'input_631000.json',
             HERE/'fit_631000.json',HERE/'run.py',HERE/'PIN_PLAN.md',Path(__file__)]})
if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    assert all(solver.value(v)==q[c] for c,v in enumerate(origin))
    assert all(solver.value(v)==source['codes'][p][t] for (p,t),v in inputs.items())
save(HERE/'pinned.json',out)
print(out['status'],out['wall_seconds'])
