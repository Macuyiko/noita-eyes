"""One unknown-order solve given exactly the declared partial-key payload."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import model

path=Path(sys.argv[1]);folder=path.parent
def stage(value):
    with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':value,'monotonic':time.monotonic(),'pid':os.getpid()})+'\n')
def log(value):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(value+'\n')
stage('WORKER_ENTER');d=json.loads(path.read_text())
assert set(d)=={'rows','n','cap','alignments','seed','H','left','wall','workers','baseline_proto_sha256'}
assert (d['n'],d['cap'],d['wall'],d['workers'])==(83,26,600,1)
assert sum(map(len,d['rows'])) in [688,946]
stage('BUILD_ENTER');built=model.build(d['rows'],83,26,d['alignments'],d['H'],d['left']);stage('BUILD_EXIT')
assert built[-1]==d['baseline_proto_sha256']
m,p,k,active,slots,counts,base=built
proto=str(m.Proto()).encode()
s=cp_model.CpSolver();s.parameters.num_workers=1;s.parameters.random_seed=d['seed']
s.parameters.max_time_in_seconds=600
assert s.parameters.max_deterministic_time==float('inf')
s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False;s.log_callback=log
stage('SOLVE_ENTER');status=s.Solve(m);stage('SOLVE_EXIT');r=s.ResponseProto()
fit={'status':s.StatusName(status),'key':None,'wall_seconds':s.WallTime(),'deterministic_time':r.deterministic_time,
     'workers':1,'seed':d['seed'],'wall_limit':600,'deterministic_limit':None,'branches':s.NumBranches(),
     'conflicts':s.NumConflicts(),'response_stats':s.ResponseStats(),'parameters':str(s.parameters),
     'baseline_proto_sha256':base,'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),
     'model_proto_text_bytes':len(proto),'model_stats':m.ModelStats(),'model_counts':counts,
     'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'ortools_version':ortools.__version__,
     'dependencies':{str(f):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]}}
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    deck=[None]*83
    for c,v in enumerate(p):deck[s.Value(v)]=c
    fit['key']={'deck':deck,'depth':s.Value(k),'active':[j for j,v in enumerate(active) if s.Value(v)],
                'prefix_slots':[[s.Value(v) for v in row] for row in slots]}
stage('SERIALIZE');print(json.dumps(fit,sort_keys=True),flush=True)
