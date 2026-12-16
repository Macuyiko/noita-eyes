"""Source-policy body-only native solve; no first-symbol/meaning claim."""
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
def stage(s):
    with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':s,'monotonic':time.monotonic(),'pid':os.getpid()})+'\n')
def log(line):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(line+'\n')
stage('WORKER_ENTER');d=json.loads(path.read_text())
assert set(d)=={'rows','n','cap','seed','wall','deterministic','workers','alignments'}
assert (d['n'],d['cap'],d['wall'],d['deterministic'],d['workers'])==(83,30,1200,1000,4)
assert sum(map(len,d['rows']))==937 and d['alignments']==[]
stage('BUILD_ENTER');m,p,k,active,slots,counts=model.build(d['rows'],83,30);stage('BUILD_EXIT')
proto=str(m.Proto()).encode();counts['selector_equalities']=0
s=cp_model.CpSolver();s.parameters.num_workers=4;s.parameters.random_seed=d['seed']
s.parameters.max_time_in_seconds=1200;s.parameters.max_deterministic_time=1000
s.parameters.log_search_progress=True;s.parameters.log_to_stdout=False;s.log_callback=log
stage('SOLVE_ENTER');status=s.Solve(m);stage('SOLVE_EXIT');r=s.ResponseProto()
fit={'status':s.StatusName(status),'workers':4,'seed':d['seed'],'wall_limit':1200,'deterministic_limit':1000,
     'wall_seconds':s.WallTime(),'deterministic_time':r.deterministic_time,'conflicts':s.NumConflicts(),
     'branches':s.NumBranches(),'model_counts':counts,'model_proto_text_sha256':hashlib.sha256(proto).hexdigest(),
     'model_proto_text_bytes':len(proto),'model_stats':m.ModelStats(),'response_stats':s.ResponseStats(),
     'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'ortools_version':ortools.__version__,
     'dependencies':{str(f):hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [sys.executable,ortools.__file__,cp_model.__file__,cp_model_helper.__file__]},'key':None}
if status in [cp_model.FEASIBLE,cp_model.OPTIMAL]:
    deck=[None]*83
    for c,v in enumerate(p):deck[s.Value(v)]=c
    fit['key']={'deck':deck,'depth':s.Value(k),'active':[i for i,v in enumerate(active) if s.Value(v)],
                'prefix_slots':[[s.Value(v) for v in row] for row in slots]}
stage('SERIALIZE');print(json.dumps(fit,sort_keys=True),flush=True)
