import hashlib
import importlib.util
import json
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PRIMARY=HERE/'run.py'
spec=importlib.util.spec_from_file_location('large_position_encoder',PRIMARY)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)


def main():
    assert (HERE/'result.json').exists(),'blind run must finish first'
    src=json.loads((HERE/'source.json').read_bytes());rows=[src['rows'][p] for p in P.TRAIN]
    model,key=P.build(rows,13,5,37);assert not model.validate()
    for v,value in zip(key,src['canonical_chart']):
        model.add(v==value)
    solver=cp_model.CpSolver();solver.parameters.num_workers=16
    solver.parameters.random_seed=650;solver.parameters.max_time_in_seconds=30
    status=solver.solve(model)
    files=[PRIMARY,HERE/'PLAN.md',HERE/'PIN_CHECK_PLAN.md',Path(__file__),HERE/'source.json',HERE/'result.json']
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             supplied_chart_sha256=P.digest(src['canonical_chart']),train_sha256=P.digest(rows),
             status=solver.status_name(status),seconds=solver.wall_time,workers=16,
             branches=solver.num_branches,conflicts=solver.num_conflicts,
             known_key_validation_only=True,blind_gate_unchanged=True)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        found=[solver.value(v) for v in key];assert found==src['canonical_chart']
        out['returned_chart_sha256']=P.digest(found)
    (HERE/'pin_check.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out),flush=True)


if __name__=='__main__':
    main()
