"""Same immutable N79 builder, longer limits, no truth or suffix input."""
import hashlib
import json
import sys
import time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'interior_recency'
sys.path.insert(0,str(PRIOR))
import model

payload=Path(sys.argv[1]);events=Path(sys.argv[2]);progress=Path(sys.argv[3])
def stage(s):
    with events.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':s,'monotonic':time.monotonic()})+'\n')
stage('WORKER_ENTER')
data=json.loads(payload.read_text())
assert set(data)=={'rows','n','cap','seed','wall','deterministic'}
assert data['n']==83 and data['cap']==26 and data['wall']==600 and data['deterministic']==300
stage('BUILD_ENTER')
m,p,k,active,slots,counts=model.build(data['rows'],data['n'],data['cap'])
stage('BUILD_EXIT')
proto=str(m.Proto()).encode()
solver=cp_model.CpSolver()
solver.parameters.num_workers=1
solver.parameters.random_seed=data['seed']
solver.parameters.max_time_in_seconds=600
solver.parameters.max_deterministic_time=300
solver.parameters.log_search_progress=True
solver.parameters.log_to_stdout=False
def log(line):
    with progress.open('a',encoding='utf-8') as f:f.write(line+'\n')
solver.log_callback=log
stage('SOLVE_ENTER')
status=solver.Solve(m)
stage('SOLVE_EXIT')
r=solver.ResponseProto()
fit={'status':solver.StatusName(status),'workers':1,'seed':data['seed'],
     'wall_limit':600,'deterministic_limit':300,'wall_seconds':solver.WallTime(),
     'deterministic_time':r.deterministic_time,'conflicts':solver.NumConflicts(),'branches':solver.NumBranches(),
     'model_counts':counts,'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),
     'model_proto_text_bytes':len(proto),'response_stats':solver.ResponseStats(),'key':None,
     'input_sha256':hashlib.sha256(payload.read_bytes()).hexdigest(),'ortools_version':ortools.__version__,
     'dependencies':{str(f):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]}}
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    deck=[None]*83
    for c,v in enumerate(p):deck[solver.Value(v)]=c
    fit['key']={'deck':deck,'depth':solver.Value(k),'active':[j for j,v in enumerate(active) if solver.Value(v)],
                'prefix_slots':[[solver.Value(v) for v in row] for row in slots]}
stage('SERIALIZE')
print(json.dumps(fit,sort_keys=True),flush=True)
