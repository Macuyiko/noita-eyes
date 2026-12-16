import os,sys,time
from common import *
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import model
path=Path(sys.argv[1]);folder=path.parent;started=time.monotonic()
def stage(name):
    with (folder/'events.jsonl').open('a') as f:f.write(json.dumps(dict(stage=name,time=time.monotonic(),pid=os.getpid()))+'\n')
def log(line):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(line+'\n')
stage('WORKER_ENTER');data=read(path);assert set(data)=={'rows','ring','n','seed','wall'} and (data['n'],data['seed'],data['wall'])==(83,128,300)
assert data['ring']==source_ring() and sum(map(len,data['rows']))==688 and len(data['rows'])==9 and all(0<=c<83 for row in data['rows'] for c in row)
rows,labelorder=canonical(data['rows']);stage('BUILD_ENTER');m,q,paths,counts=model.build(rows,data['ring']);assert m.Validate()=='';stage('BUILD_EXIT')
solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=300;solver.parameters.random_seed=128
assert solver.parameters.max_deterministic_time==float('inf');solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;solver.log_callback=log
stage('SOLVE_ENTER');status=solver.Solve(m);stage('SOLVE_EXIT');response=solver.ResponseProto();key=None
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    canonq=[solver.Value(v) for v in q];inverse={raw:i for i,raw in enumerate(labelorder)};key=[canonq[inverse[raw]] for raw in range(83)]
result=dict(status=solver.StatusName(status),q=key,key_sha256=digest(key) if key else None,canonical_label_order=labelorder,prefix_positions=[[solver.Value(v) for v in row] for row in paths] if key else None,model_counts=counts,model_stats=m.ModelStats(),model_proto_sha256=model.proto_hash(m),native_wall=solver.WallTime(),deterministic_time=response.deterministic_time,native_limit=300,deterministic_limit=None,workers=1,seed=128,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),parameters=str(solver.parameters),response_stats=solver.ResponseStats(),worker_seconds=time.monotonic()-started,input_sha256=sha(path),ortools_version=ortools.__version__,runtime_files={str(p):sha(p) for p in [Path(cp_model.__file__),Path(cp_model_helper.__file__)]},code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','model.py','worker.py']})
print(json.dumps(result,separators=(',',':')),flush=True)
