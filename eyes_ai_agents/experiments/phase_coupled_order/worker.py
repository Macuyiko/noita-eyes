import os,sys,time
import ortools
from ortools.sat.python import cp_model,cp_model_helper
import model
from common import *
path=Path(sys.argv[1]);folder=path.parent;started=time.monotonic()
def stage(name):
    with (folder/'events.jsonl').open('a') as f:f.write(json.dumps(dict(stage=name,time=time.monotonic(),pid=os.getpid()))+'\n')
def log(line):
    with (folder/'progress.log').open('a',encoding='utf-8') as f:f.write(line+'\n')
stage('WORKER_ENTER');d=read(path);assert set(d)=={'rows','ring','n','seed','wall','estimator_stdout_sha256'} and (d['n'],d['seed'],d['wall'])==(83,130,300) and d['ring']==source_ring() and sum(map(len,d['rows']))==688
hintfile=folder.parent/'estimator/stdout.txt';assert sha(hintfile)==d['estimator_stdout_sha256'];estimate=read(hintfile);assert estimate['status']=='HEURISTIC_CANDIDATE' and estimate['proposals']==2000000
rows,labels=canonical(d['rows']);assert read(folder.parent/'estimator/spectral.json')['labels']==labels;qh=[estimate['q'][raw] for raw in labels];assert sorted(qh)==list(range(83))
stage('BUILD_ENTER');m,r,h,paths,counts=model.build(rows,d['ring']);basehash=model.proto_hash(m);hint=model.add_hint(m,r,h,qh);save(folder/'hint.json',dict(source_stdout_sha256=sha(hintfile),q_canonical=qh,**hint));assert m.Validate()=='';stage('BUILD_EXIT')
solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=300;solver.parameters.random_seed=130;solver.parameters.repair_hint=True;solver.parameters.hint_conflict_limit=10000;assert solver.parameters.max_deterministic_time==float('inf');solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False;solver.log_callback=log
stage('SOLVE_ENTER');status=solver.Solve(m);stage('SOLVE_EXIT');response=solver.ResponseProto();q=None;relative=None;phase=None
if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    relative=[solver.Value(v) for v in r];phase=solver.Value(h);canonq=[(v+phase)%83 for v in relative];q=[canonq[labels.index(raw)] for raw in range(83)]
result=dict(status=solver.StatusName(status),q=q,key_sha256=digest(q) if q else None,relative=relative,phase=phase,prefix_positions=[[solver.Value(v) for v in row] for row in paths] if q else None,model_counts=counts,model_stats=m.ModelStats(),model_base_sha256=basehash,model_proto_sha256=model.proto_hash(m),canonical_labels=labels,hint_sha256=sha(folder/'hint.json'),native_wall=solver.WallTime(),deterministic_time=response.deterministic_time,native_limit=300,deterministic_limit=None,workers=1,seed=130,repair_hint=True,hint_conflict_limit=10000,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),parameters=str(solver.parameters),response_stats=solver.ResponseStats(),worker_seconds=time.monotonic()-started,input_sha256=sha(path),ortools_version=ortools.__version__,runtime_files={str(p):sha(p) for p in [Path(cp_model.__file__),Path(cp_model_helper.__file__)]},code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','model.py','worker.py']})
print(json.dumps(result,separators=(',',':')),flush=True)
