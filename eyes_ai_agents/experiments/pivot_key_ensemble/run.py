import hashlib
import importlib.util
import json
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ENGINE=ROOT/'experiments/pivot_order_cp/run.py'
TINY=ROOT/'experiments/pivot_order_frontier/result.json'
OLD=ROOT/'experiments/pivot_affine_chart/source.json'
spec=importlib.util.spec_from_file_location('sparse_position_engine',ENGINE)
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
S=C.S


def enumerate_keys(rows,n,seconds=60,key_cap=128):
    started=time.monotonic();model,initial=C.build(rows,n);assert not model.validate()
    decks=[];solves=[];complete=False
    while len(decks)<key_cap:
        remaining=seconds-(time.monotonic()-started)
        if remaining<=0:
            break
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.random_seed=646;solver.parameters.max_time_in_seconds=remaining
        solver.parameters.stop_after_first_solution=True
        status=solver.solve(model)
        solves.append(dict(status=solver.status_name(status),seconds=solver.wall_time,
                           branches=solver.num_branches,conflicts=solver.num_conflicts))
        if status==cp_model.INFEASIBLE:
            complete=True;break
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            break
        q=[solver.value(x) for x in initial];deck=[q.index(i) for i in range(n)]
        assert deck not in decks;decks.append(deck)
        model.add_forbidden_assignments(initial,[q])
    return dict(decks=decks,complete=complete,solves=solves,seconds=time.monotonic()-started,
                key_cap=key_cap,time_cap=seconds,freeze_sha256=S.digest(decks))


def consensus(rows):
    if not rows:
        return None
    return [[next(iter(values)) if len(values)==1 else None
             for values in (set(v) for v in zip(*panels))]
            for panels in zip(*rows)]


def evaluate(src):
    inverse={x:i for i,x in enumerate(src['labels'])}
    pair_rows=[[S.PAIRS[inverse[x]] for x in src['rows'][p] if inverse[x]<78] for p in S.TRAIN]
    r=enumerate_keys(pair_rows,13);frozen=r['freeze_sha256'];decodes=[]
    for deck in r['decks']:
        train=S.decode([src['rows'][p] for p in S.TRAIN],src['labels'],deck)
        assert train is not None
        reserve=S.decode([src['rows'][p] for p in S.RESERVE],src['labels'],deck)
        decodes.append(dict(deck=deck,train=train,reserve=reserve,
                            key_sha256=S.digest(dict(labels=src['labels'],deck=deck))))
    assert S.digest(r['decks'])==frozen
    surviving=[d for d in decodes if d['reserve'] is not None]
    before=consensus([d['train'] for d in decodes])
    after=consensus([d['reserve'] for d in surviving]) if r['complete'] else None
    r.update(decodes=decodes,train_consensus=before,reserve_consensus_after_ciphertext_filter=after,
             reserve_valid_keys=len(surviving),original_key_present=src['deck'] in r['decks'],
             reserve_exact_after_filter=after==[src['inputs'][p] for p in S.RESERVE])
    return r


def main():
    small=[]
    for c in json.loads(TINY.read_bytes())['tiny']:
        r=enumerate_keys(c['rows'],c['n'])
        assert r['complete']
        assert bool(r['decks'])==c['truth']
        assert all(S.physical_valid(deck,c['rows']) for deck in r['decks'])
        small.append(dict(n=c['n'],rows=c['rows'],result=r))
    print('tiny',len(small),'complete',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=[len(full[n]) for n in S.NAMES]
    assert sum(lengths)==1036
    sources=[dict(source=json.loads(OLD.read_bytes()),exposure='old N647 post-evaluation diagnostic')]
    sources += [dict(source=S.source(seed,lengths),exposure='fresh known-chart calibration') for seed in range(648000,648004)]
    controls=[]
    for case in sources:
        r=evaluate(case['source']);controls.append(dict(**case,result=r))
        print('source',case['source']['seed'],'complete',r['complete'],'trainkeys',len(r['decks']),
              'reservevalid',r['reserve_valid_keys'],'exact',r['reserve_exact_after_filter'],round(r['seconds'],3),flush=True)
    files=[ROOT/'data/corpus.json',ENGINE,C.GENERATOR,TINY,OLD,HERE/'PLAN.md',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    d=dict(hashes=hashes,tiny=small,controls=controls,actual_fits=0,
           all_complete=all(c['result']['complete'] for c in controls))
    (HERE/'result.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
