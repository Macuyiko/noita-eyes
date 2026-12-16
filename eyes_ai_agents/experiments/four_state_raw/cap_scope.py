import hashlib,json,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent
inp=json.loads((HERE/'inputs.json').read_bytes());rows=inp['actual']['full']
pairs=sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])})
assert set(pairs)=={(x,y) for row in inp['control']['full'].values() for x,y in zip(row,row[1:])}
bad=[(x,y) for x in range(1,15) for y in range(1,15) if x&y==y]
for sn in ['source0','source1']:
    read=inp[sn]['key']['readout'];D={c:sum(1<<s for s in range(4) if c in read[s]) for c in range(83)}
    assert all(1<=D[c]<=14 for c in D)
    assert all((D[x],D[y]) not in bad for row in inp[sn]['full'].values() for x,y in zip(row,row[1:]))
m=cp_model.CpModel();v=[m.NewIntVar(1,14,f'D{c}') for c in range(83)]
for x,y in pairs:m.AddForbiddenAssignments([v[x],v[y]],bad)
solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=30
solver.parameters.random_seed=785;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
with (HERE/'cap_scope.log').open('w') as log:
    solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
    start=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-start
out=dict(status=solver.StatusName(status),seconds=elapsed,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),pairs=pairs,
         hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['CAP_SCOPE.md','cap_scope.py','inputs.json']})
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:out['domains']=[solver.Value(x) for x in v]
(HERE/'cap_scope_result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['pairs','hashes','domains']}))
