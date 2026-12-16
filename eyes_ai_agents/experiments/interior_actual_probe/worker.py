"""One first-candidate portfolio solve, actual or matched control prefixes."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'aligned_interior'))
import engine

input_path=Path(sys.argv[1]);folder=input_path.parent
def stage(s):
    with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':s,'monotonic':time.monotonic(),'pid':os.getpid()})+'\n')
def log(line):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(line+'\n')
stage('WORKER_ENTER')
data=json.loads(input_path.read_text());assert set(data)=={'rows','n','cap','seed','wall','deterministic','workers','alignments'}
assert (data['n'],data['cap'],data['wall'],data['deterministic'],data['workers'])==(83,26,1200,1000,4)
assert sum(map(len,data['rows']))==946
stage('BUILD_ENTER');m,p,k,active,slots,counts=engine.build(data['rows'],83,26,data['alignments']);stage('BUILD_EXIT')
proto=str(m.Proto()).encode()
solver=cp_model.CpSolver();solver.parameters.num_workers=4;solver.parameters.random_seed=data['seed']
solver.parameters.max_time_in_seconds=1200;solver.parameters.max_deterministic_time=1000
solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;solver.log_callback=log
stage('SOLVE_ENTER');status=solver.Solve(m);stage('SOLVE_EXIT')
r=solver.ResponseProto()
fit={'status':solver.StatusName(status),'workers':4,'seed':data['seed'],'wall_limit':1200,'deterministic_limit':1000,
     'wall_seconds':solver.WallTime(),'deterministic_time':r.deterministic_time,'conflicts':solver.NumConflicts(),
     'branches':solver.NumBranches(),'model_counts':counts,'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),
     'model_proto_text_bytes':len(proto),'model_stats':m.ModelStats(),'response_stats':solver.ResponseStats(),
     'input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'ortools_version':ortools.__version__,
     'dependencies':{str(f):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]},'key':None}
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    deck=[None]*83
    for c,v in enumerate(p):deck[solver.Value(v)]=c
    fit['key']={'deck':deck,'depth':solver.Value(k),'active':[i for i,v in enumerate(active) if solver.Value(v)],
                'prefix_slots':[[solver.Value(v) for v in row] for row in slots]}
stage('SERIALIZE');print(json.dumps(fit,sort_keys=True),flush=True)
