"""N81 prefix+explicit-hypothesis worker, no key/letter/suffix payload."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import engine

input_path=Path(sys.argv[1]);folder=input_path.parent
def stage(s):
    with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':s,'monotonic':time.monotonic(),'pid':os.getpid()})+'\n')
def log(s):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(s+'\n')
stage('WORKER_ENTER')
data=json.loads(input_path.read_text())
assert set(data)=={'rows','n','cap','seed','wall','deterministic','alignments'}
assert data['n']==83 and data['cap']==26 and data['wall']==600 and data['deterministic']==300
assert sum(map(len,data['rows']))==946
stage('BUILD_ENTER')
m,p,k,active,slots,counts=engine.build(data['rows'],83,26,data['alignments'])
stage('BUILD_EXIT')
proto=str(m.Proto()).encode()
s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.random_seed=data['seed']
s.parameters.max_time_in_seconds=600;s.parameters.max_deterministic_time=300
s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False;s.log_callback=log
stage('SOLVE_ENTER');status=s.Solve(m);stage('SOLVE_EXIT')
r=s.ResponseProto()
fit={'status':s.StatusName(status),'workers':1,'seed':data['seed'],'wall_limit':600,'deterministic_limit':300,
     'wall_seconds':s.WallTime(),'deterministic_time':r.deterministic_time,'conflicts':s.NumConflicts(),
     'branches':s.NumBranches(),'model_counts':counts,'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),
     'model_proto_text_bytes':len(proto),'model_stats':m.ModelStats(),'response_stats':s.ResponseStats(),
     'input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'ortools_version':ortools.__version__,
     'dependencies':{str(f):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]},'key':None}
if status in [cp_model.FEASIBLE,cp_model.OPTIMAL]:
    deck=[None]*83
    for c,v in enumerate(p):deck[s.Value(v)]=c
    fit['key']={'deck':deck,'depth':s.Value(k),'active':[i for i,v in enumerate(active) if s.Value(v)],
                'prefix_slots':[[s.Value(v) for v in row] for row in slots]}
stage('SERIALIZE');print(json.dumps(fit,sort_keys=True),flush=True)
