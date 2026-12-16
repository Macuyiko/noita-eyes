import hashlib,json,sys,time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model
job=Path(sys.argv[1]);r=json.loads(job.read_text());model=cp_model.CpModel();arcs=[];variables={}
for a,b in r['arcs']:
    v=model.new_bool_var(f'e_{a}_{b}');variables[a,b]=v;arcs.append((a,b,v))
model.add_circuit(arcs);model.add(sum(v for (a,b),v in variables.items() if a==b)==r['cap'])
solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=30;solver.parameters.num_search_workers=4;solver.parameters.random_seed=257001
start=time.monotonic();status=solver.solve(model)
out=dict(status=solver.status_name(status),seconds=time.monotonic()-start,wall=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,ortools=ortools.__version__,model_sha256=hashlib.sha256(model.proto.SerializeToString()).hexdigest(),job_sha256=hashlib.sha256(job.read_bytes()).hexdigest(),selected=[[a,b] for (a,b),v in variables.items() if solver.value(v)] if status in [cp_model.FEASIBLE,cp_model.OPTIMAL] else None)
job.with_suffix('.out.json').write_text(json.dumps(out,indent=2)+'\n')
