import hashlib
import importlib.util
import json
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ENCODER=ROOT/'experiments/pivot_unknown_chart/run.py';SYMMETRY=ROOT/'experiments/pivot_head_canonical/symmetry.py'
TINY=ROOT/'experiments/pivot_unknown_chart/preflight.json'


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


P=module(ENCODER,'physical_history_encoder');Q=module(SYMMETRY,'head_name_canonicalization')


def fit(rows,n,u,cap,seconds=600):
    started=time.monotonic();model,chart=P.build(rows,n,u,cap)
    used=Q.find_used(model,(n-1)*(n-2)//2+u);Q.add_cuts(model,chart,used,n,u)
    assert not model.validate();assert len(model.proto.solution_hint.vars)==0
    model_hash=hashlib.sha256(str(model.proto).encode()).hexdigest()
    size=dict(variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if n==13:
        print('model ready',size,'workers16',flush=True)
    solver=cp_model.CpSolver();solver.parameters.num_workers=16;solver.parameters.random_seed=654
    solver.parameters.max_time_in_seconds=max(0.001,seconds-(time.monotonic()-started))
    solver.parameters.stop_after_first_solution=True
    status=solver.solve(model)
    r=dict(status=solver.status_name(status),seconds=time.monotonic()-started,native_seconds=solver.wall_time,
           branches=solver.num_branches,conflicts=solver.num_conflicts,workers=16,seed=654,time_cap=seconds,
           model=size,model_sha256=model_hash,train_sha256=P.digest(rows),hint_count=0)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        key=[solver.value(x) for x in chart];decoded=P.decode(rows,key,n,u,cap);assert decoded is not None
        required=Q.required_alphabet(key,{c for row in decoded for c in row},n,u)
        assert len(required)<=cap
        r.update(chart=key,chart_freeze_sha256=P.digest(key),train_decoded=decoded,required_train_palette=sorted(required))
    return r


def preflight():
    out=[]
    for c in json.loads(TINY.read_bytes()):
        r=fit(c['rows'],c['n'],c['u'],c['cap'],seconds=3)
        assert r['status'] not in ('UNKNOWN','MODEL_INVALID')
        assert ('chart' in r)==c['oracle']['sat']
        out.append(dict(n=c['n'],u=c['u'],cap=c['cap'],rows=c['rows'],oracle=c['oracle'],result=r))
    return out


def full_check(rows,r,n,u,cap):
    if 'chart' not in r:
        return None
    key=r['chart'];frozen=r['chart_freeze_sha256']
    decoded=P.decode(rows,key,n,u,cap)
    if decoded is not None:
        needed=Q.required_alphabet(key,{c for row in decoded for c in row},n,u)
        if len(needed)>cap:
            decoded=None
    assert P.digest(key)==frozen
    return decoded


def main():
    small=preflight();print('preflight',len(small),'PASS',flush=True)
    (HERE/'preflight.json').write_text(json.dumps(small,indent=2)+'\n',encoding='utf-8')
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];raw=[full[n] for n in P.NAMES];assert sum(map(len,raw))==1036
    src=P.source(654000,13,5,37,list(map(len,raw)))
    known=Q.normalize(src['canonical_chart'],src['palette'],13,5)
    assert P.decode(src['rows'],known['chart'],13,5,37)==[[known['code_map'][c] for c in rr] for rr in src['canonical_inputs']]
    (HERE/'source.json').write_text(json.dumps(dict(source=src,known_normal_form=known),indent=2)+'\n',encoding='utf-8')
    control=fit([src['rows'][p] for p in P.TRAIN],13,5,37)
    alignment=None
    if 'chart' in control:
        alignment=Q.training_alignment(control['train_decoded'],[src['canonical_inputs'][p] for p in P.TRAIN])
    pairs=sorted(alignment.items()) if alignment is not None else None
    align_hash=P.digest(pairs)
    decoded=full_check(src['rows'],control,13,5,37)
    reserve=[decoded[p] for p in P.RESERVE] if decoded is not None else None
    aligned=Q.apply_alignment(reserve,alignment) if reserve is not None else None
    assert P.digest(pairs)==align_hash
    gate=aligned==[src['canonical_inputs'][p] for p in P.RESERVE]
    c=dict(result=control,alignment_pairs=pairs,alignment_freeze_sha256=align_hash,
           full_decoded=decoded,aligned_reserve=aligned,gate_pass=bool(gate))
    (HERE/'control.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf-8')
    print('control',control['status'],round(control['seconds'],3),'gate',gate,flush=True)
    actual=None
    if gate:
        result=fit([raw[p] for p in P.TRAIN],13,5,37)
        actual=dict(result=result,full_decoded=full_check(raw,result,13,5,37),retrospective=True)
        (HERE/'target.json').write_text(json.dumps(actual,indent=2)+'\n',encoding='utf-8')
        print('target',result['status'],round(result['seconds'],3),'fullfit',actual['full_decoded'] is not None,flush=True)
    files=[ROOT/'data/corpus.json',ENCODER,SYMMETRY,TINY,HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'control.json']
    if actual is not None:
        files.append(HERE/'target.json')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    out=dict(hashes=hashes,gate_pass=bool(gate),actual_admitted=actual is not None,
             control_status=control['status'],target_status=actual['result']['status'] if actual else None)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
