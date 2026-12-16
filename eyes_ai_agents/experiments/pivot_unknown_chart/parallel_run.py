import hashlib
import importlib.util
import json
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PRIMARY=HERE/'run.py'
spec=importlib.util.spec_from_file_location('frozen_encoder',PRIMARY)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)


def main():
    original=json.loads((HERE/'result.json').read_bytes())
    src=json.loads((HERE/'source.json').read_bytes());rows=[src['rows'][p] for p in P.TRAIN]
    started=time.monotonic();model,key=P.build(rows,13,5,37);assert not model.validate()
    model_hash=hashlib.sha256(str(model.proto).encode()).hexdigest()
    print('parallel model ready, workers16',len(model.proto.variables),len(model.proto.constraints),flush=True)
    keys=[];solves=[];complete=False
    while len(keys)<128:
        remaining=600-(time.monotonic()-started)
        if remaining<=0:
            break
        solver=cp_model.CpSolver();solver.parameters.num_workers=16
        solver.parameters.random_seed=650;solver.parameters.max_time_in_seconds=remaining
        solver.parameters.stop_after_first_solution=True
        status=solver.solve(model)
        solves.append(dict(status=solver.status_name(status),seconds=solver.wall_time,
                           branches=solver.num_branches,conflicts=solver.num_conflicts))
        if status==cp_model.INFEASIBLE:
            complete=True;break
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            break
        chart=[solver.value(v) for v in key];assert chart not in keys
        assert P.decode(rows,chart,13,5,37) is not None
        keys.append(chart);model.add_forbidden_assignments(key,[chart])
        print('parallel returned key',len(keys),'elapsed',time.monotonic()-started,flush=True)
    frozen=P.digest(keys);decodes=[]
    for chart in keys:
        decodes.append(dict(key_sha256=P.digest(chart),all_decoded=P.decode(src['rows'],chart,13,5,37)))
    assert P.digest(keys)==frozen
    valid=[d['all_decoded'] for d in decodes if d['all_decoded'] is not None]
    gate=complete and bool(valid) and all(x==src['canonical_inputs'] for x in valid)
    files=[PRIMARY,HERE/'PLAN.md',HERE/'PARALLEL_PLAN.md',Path(__file__),HERE/'source.json',HERE/'result.json']
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             workers=16,seed=650,time_cap=600,key_cap=128,model_sha256=model_hash,
             train_sha256=P.digest(rows),keys=keys,solves=solves,complete=complete,
             seconds=time.monotonic()-started,freeze_sha256=frozen,decodes=decodes,
             gate_pass=bool(gate),actual_fits=0,
             prior_single_worker_status=[s['status'] for s in original['result']['solves']])
    (HERE/'parallel_result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('parallel DONE',out['seconds'],complete,len(keys),solves[-1] if solves else None,flush=True)


if __name__=='__main__':
    main()
