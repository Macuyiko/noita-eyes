import hashlib
import importlib.util
import json
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
GENERATOR=ROOT/'experiments/pivot_order_recovery/run.py'
TINY=ROOT/'experiments/pivot_order_frontier/result.json'
spec=importlib.util.spec_from_file_location('calibration_source',GENERATOR)
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)


def build(rows,n):
    model=cp_model.CpModel()
    initial=[model.new_int_var(0,n-1,f'q{c}') for c in range(n)]
    model.add_all_different(initial)
    for p,row in enumerate(rows):
        positions=initial[:];previous=None;previous_left=None
        for t,(a,b) in enumerate(row):
            pa,pb=positions[a],positions[b]
            model.add(pa>=1);model.add(pb>=1)
            lo=model.new_int_var(1,n-2,f'l{p}_{t}')
            hi=model.new_int_var(2,n-1,f'h{p}_{t}')
            model.add_min_equality(lo,[pa,pb]);model.add_max_equality(hi,[pa,pb])
            left=model.new_bool_var(f'left{p}_{t}')
            model.add(pa<pb).only_enforce_if(left)
            model.add(pa>pb).only_enforce_if(left.Not())
            after=positions[:]
            after[a]=model.new_int_var(0,n-2,f'a{p}_{t}')
            after[b]=model.new_int_var(0,n-2,f'b{p}_{t}')
            model.add(after[a]==0).only_enforce_if(left)
            model.add(after[a]==lo).only_enforce_if(left.Not())
            model.add(after[b]==lo).only_enforce_if(left)
            model.add(after[b]==0).only_enforce_if(left.Not())
            possible=range(n) if previous is None else previous
            for c in possible:
                if c in (a,b):
                    continue
                if previous is None:
                    pivot=model.new_bool_var(f'pivot{p}_{t}_{c}')
                    model.add(positions[c]==0).only_enforce_if(pivot)
                    model.add(positions[c]!=0).only_enforce_if(pivot.Not())
                else:
                    pivot=previous_left if c==previous[0] else previous_left.Not()
                after[c]=model.new_int_var(1,n-1,f'm{p}_{t}_{c}')
                model.add(after[c]==hi).only_enforce_if(pivot)
                model.add(after[c]==positions[c]).only_enforce_if(pivot.Not())
            model.add_all_different(after)
            positions=after;previous=(a,b);previous_left=left
    return model,initial


def solve(rows,n,seconds=60):
    model,initial=build(rows,n);validation=model.validate();assert not validation,validation
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=seconds;solver.parameters.random_seed=646
    solver.parameters.stop_after_first_solution=True
    status=solver.solve(model)
    result=dict(status=solver.status_name(status),seconds=solver.wall_time,
                branches=solver.num_branches,conflicts=solver.num_conflicts,
                variables=len(model.proto.variables),constraints=len(model.proto.constraints),model_validation=validation)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        q=[solver.value(x) for x in initial]
        result['deck']=[q.index(i) for i in range(n)]
    return result


def main():
    small=[]
    for case in json.loads(TINY.read_bytes())['tiny']:
        result=solve(case['rows'],case['n'])
        assert result['status'] not in ('UNKNOWN','MODEL_INVALID')
        assert ('deck' in result)==case['truth']
        if case['truth']:
            assert S.physical_valid(result['deck'],case['rows'])
        small.append(dict(n=case['n'],rows=case['rows'],truth=case['truth'],result=result))
    print('tiny',len(small),'PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in S.NAMES]
    assert sum(lengths)==1036;controls=[]
    for seed in range(646000,646004):
        src=S.source(seed,lengths);inverse={x:i for i,x in enumerate(src['labels'])}
        rows=[[S.PAIRS[inverse[x]] for x in src['rows'][p] if inverse[x]<78] for p in S.TRAIN]
        result=solve(rows,13)
        if 'deck' in result:
            train=S.decode([src['rows'][p] for p in S.TRAIN],src['labels'],result['deck'])
            assert train is not None
            reserve=S.decode([src['rows'][p] for p in S.RESERVE],src['labels'],result['deck'])
            result.update(train_decoded=train,reserve_decoded=reserve,
                          exact_original_deck=result['deck']==src['deck'],reserve_exact=reserve==[src['inputs'][p] for p in S.RESERVE])
        else:
            result['reserve_exact']=False
        controls.append(dict(source=src,result=result))
        print('source',seed,result['status'],round(result['seconds'],3),'reserve',result['reserve_exact'],flush=True)
        if not result['reserve_exact']:
            break
    files=[ROOT/'data/corpus.json',GENERATOR,TINY,HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    d=dict(hashes=hashes,tiny=small,controls=controls,train_panels=S.TRAIN,reserve_panels=S.RESERVE,
           gate_pass=len(controls)==4 and all(c['result']['reserve_exact'] for c in controls),actual_fits=0)
    (HERE/'result.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
