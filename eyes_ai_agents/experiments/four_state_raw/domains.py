import hashlib,json,time
from pathlib import Path
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent
inp=json.loads((HERE/'inputs.json').read_bytes())

def model(rows):
    m=cp_model.CpModel();a=[[m.NewBoolVar(f'a{s}_{c}') for c in range(83)] for s in range(4)]
    for s in range(4):m.Add(sum(a[s])<=37)
    for c in range(83):m.Add(sum(a[s][c] for s in range(4))>=1);m.Add(sum(a[s][c] for s in range(4))<=3)
    for x,y in sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])}):
        witnesses=[]
        for s in range(4):
            b=m.NewBoolVar(f'b{s}_{x}_{y}');m.AddImplication(b,a[s][y]);m.AddImplication(b,a[s][x].Not());witnesses.append(b)
        m.AddBoolOr(witnesses)
    return m,a

for name in ['source0','source1']:
    rows=inp[name]['full'];read=inp[name]['key']['readout'];D={c:{s for s in range(4) if c in read[s]} for c in range(83)}
    assert all(D[c] and len(D[c])<4 for c in range(83))
    assert all(D[y]-D[x] for row in rows.values() for x,y in zip(row,row[1:]))
records=[]
for name in ['actual','control']:
    m,a=model(inp[name]['full']);solver=cp_model.CpSolver();solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=30;solver.parameters.random_seed=785
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(name+'_domains.log')).open('w') as log:
        solver.log_callback=lambda line:(log.write(line+'\n'),log.flush())
        start=time.monotonic();status=solver.Solve(m);elapsed=time.monotonic()-start
    rec=dict(name=name,status=solver.StatusName(status),seconds=elapsed,branches=solver.NumBranches(),conflicts=solver.NumConflicts())
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:rec['domains']=[[solver.Value(a[s][c]) for c in range(83)] for s in range(4)]
    records.append(rec);print(name,rec['status'],elapsed,flush=True)
(HERE/'domains_result.json').write_text(json.dumps(dict(records=records,hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ['CERTIFY_PLAN.md','domains.py','inputs.json']}),indent=2)+'\n')
