import hashlib
import json
import os
from pathlib import Path
import sys
import time
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import model

path=Path(sys.argv[1]);folder=path.parent;start=time.monotonic()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stage(s):
    with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(stage=s,pid=os.getpid(),time=time.monotonic()))+'\n')
def log(s):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(s+'\n')
stage('WORKER_ENTER');data=json.loads(path.read_text())
assert set(data)=={'rows','n','cap','H','label_order','seed','wall'} and (data['n'],data['cap'],data['wall'])==(83,26,180)
assert sorted(data['label_order'])==list(range(83)) and sum(map(len,data['rows']))==946
mapping={b:i for i,b in enumerate(data['label_order'])};rows=[[mapping[c] for c in row] for row in data['rows']];H=mapping[data['H']]
stage('BUILD_ENTER');m,p,k,active,slots,counts=model.build(rows,83,26,H);assert m.Validate()=='';stage('BUILD_EXIT')
solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=180;solver.parameters.random_seed=data['seed']
assert solver.parameters.max_deterministic_time==float('inf')
solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;solver.log_callback=log
stage('SOLVE_ENTER');status=solver.Solve(m);stage('SOLVE_EXIT');response=solver.ResponseProto()
result=dict(status=solver.StatusName(status),key=None,wall_seconds=solver.WallTime(),deterministic_time=response.deterministic_time,wall_limit=180,deterministic_limit=None,
    workers=1,seed=data['seed'],branches=solver.NumBranches(),conflicts=solver.NumConflicts(),response_stats=solver.ResponseStats(),parameters=str(solver.parameters),
    model_counts=counts,model_stats=m.ModelStats(),model_proto_text_sha256=model.proto_hash(m),input_sha256=sha(path),ortools_version=ortools.__version__,
    runtime_files={str(p):sha(p) for p in [Path(cp_model.__file__),Path(cp_model_helper.__file__)]},whole_worker_seconds=time.monotonic()-start,
    code_sha256={f:sha(Path(__file__).parent/f) for f in ['model.py','worker.py']})
if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    deck=[None]*83
    for c,v in enumerate(p):deck[solver.Value(v)]=data['label_order'][c]
    result['key']=dict(deck=deck,depth=solver.Value(k),active=[j for j,v in enumerate(active) if solver.Value(v)],prefix_slots=[[solver.Value(v) for v in row] for row in slots])
print(json.dumps(result,separators=(',',':')),flush=True)
