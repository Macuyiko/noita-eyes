import gzip,hashlib,importlib.util,itertools,json,subprocess,sys,time
from pathlib import Path
import engine
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def encoder():
    spec=importlib.util.spec_from_file_location('onehot_frozen',ROOT/'experiments/incremental_triple_words/encoding.py')
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj

def worker(name):
    import pycryptosat
    inputs=json.loads((HERE/'inputs.json').read_bytes());data=inputs['datasets'][name]
    rows=data['full'];traces=engine.paths(rows);maps=engine.maps_from(traces);enc=encoder()
    model=enc.build(9,maps,data['last']);base=enc.dimacs(model)
    with gzip.open(HERE/(name+'_base.cnf.gz'),'wb') as f:f.write(base)
    assumptions=[v if i!=1 else -v for i,v in enumerate(model['selectors'])]
    active={0}
    for w in engine.KEEP:
        for x,y in maps[w].items():active.update([x,y])
    free=set(range(84))-active
    # Same frozen raw window and forbidden card pattern, adapted only to each
    # dataset's token stream. No true source chart is used to form these cuts.
    initial={traces['E1'][45+i][1]:mask for i,mask in enumerate(inputs['pattern'])}
    if len(initial)<5:
        # Conflicting assignments to a repeated token would be impossible
        # already. Keep the positional duplicate-literal construction instead.
        assign=[[traces['E1'][45+i][1],mask] for i,mask in enumerate(inputs['pattern'])]
    else:assign=sorted(initial.items())
    seedcuts,seedgroup=engine.orbit(assign)
    started=time.monotonic();solver=pycryptosat.Solver(threads=16,verbose=1)
    solver.add_clauses(model['clauses']);solver.add_clauses(seedcuts)
    truth=None
    if 'truth' in data:
        truth=enc.assignment(model,data['truth']['chart'],data['truth']['actions'],context=1)
        signed=set(truth);assert all(any(v in signed for v in c) for c in model['clauses'])
        assert all(any(v in signed for v in c) for c in seedcuts)
    out=dict(name=name,last=data['last'],assumptions=assumptions,free_tokens=sorted(free),
        base_sha256=hashlib.sha256(base).hexdigest(),variables=model['top'],base_clauses=len(model['clauses']),
        seed_assignments=assign,seed_orbit=seedgroup,seed_clauses=len(seedcuts),iterations=[],status='UNKNOWN_BUDGET')
    def save():
        out['elapsed']=time.monotonic()-started
        (HERE/(name+'_result.json')).write_text(json.dumps(out,indent=2)+'\n')
    save()
    for iteration in range(32):
        remaining=100-(time.monotonic()-started)
        if remaining<=0:break
        print('SOLVE',name,iteration,'remaining',round(remaining,3),flush=True)
        begin=time.monotonic();sat,solution=solver.solve(assumptions=assumptions,time_limit=remaining)
        rec=dict(iteration=iteration,native_status='SAT' if sat else 'UNSAT_UNCERTIFIED' if sat is False else 'UNKNOWN',
            native_seconds=time.monotonic()-begin)
        out['iterations'].append(rec)
        if sat is not True:
            out['status']=rec['native_status'];save();break
        assert all(any(solution[abs(v)]==(v>0) for v in clause) for clause in model['clauses'])
        chart=[engine.M[next(i for i,v in enumerate(row) if solution[v])] for row in model['q']]
        actions=[[next(i for i,v in enumerate(row) if solution[v]) for row in g] for g in model['generators']]+[data['last']]
        engine.validate_chart(chart,actions,maps)
        saved=dict(chart=chart,actions=actions,signed_model=[i if solution[i] else -i for i in range(1,model['top']+1)])
        witness=HERE/f'{name}_{iteration:03}_model.json';witness.write_text(json.dumps(saved)+'\n')
        rec.update(model=witness.name,model_sha256=sha(witness))
        cert=engine.scan(chart,traces,free)
        if cert is None:cert=engine.scan(chart,traces,set())
        if cert is None:
            result=engine.frames(chart,rows,traces);rec['physical']=result;out['status']=result['status'];save();break
        cuts,group=engine.assignment_cut(chart,traces,cert)
        rec.update(certificate=cert,cut_group=group,cut_clauses=len(cuts))
        raw=('p cnf 7056 '+str(len(cuts))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in cuts)).encode()
        cutpath=HERE/f'{name}_{iteration:03}_cut.cnf.gz'
        with gzip.open(cutpath,'wb') as f:f.write(raw)
        rec.update(cut_file=cutpath.name,cut_sha256=hashlib.sha256(raw).hexdigest())
        if truth is not None:assert all(any(v in signed for v in c) for c in cuts)
        assert any(all(solution[abs(v)]!=(v>0) for v in c) for c in cuts),'cut misses proposal'
        solver.add_clauses(cuts);save()
        print('CUT',name,iteration,cert['kind'],cert['scope'],len(cert['assignments']),len(cuts),flush=True)
    else:out['status']='UNKNOWN_PROPOSAL_CAP';save()
    save();print('FINISHED',name,out['status'],out['elapsed'],flush=True)

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=json.loads((ROOT/'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json').read_bytes())
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes())
    supplied=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_bytes())
    cert=json.loads((ROOT/'experiments/triple_partial_suffix/certificate.json').read_bytes())
    datasets={'actual':dict(full=rows,last=actual['actions'][-1])}
    for i,s in enumerate(sources):datasets[f'source{i}']=dict(full=s['panels'],last=supplied[i]['actions'][-1],truth=supplied[i])
    inputs=dict(datasets=datasets,pattern=[c['mask'] for c in cert['cells']],
        exposure='All target data and stutter branch parameters exposed; source true chart only for retention assertions, not solver hints.')
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    files=['data/corpus.json','experiments/incremental_triple_words/encoding.py',
        'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json',
        'experiments/moving_triple_blank/sources.json','experiments/triple_action_cnf/supplied.json',
        'experiments/triple_partial_suffix/certificate.json','experiments/triple_physical_refinement/PLAN.md',
        'experiments/triple_physical_refinement/run.py','experiments/triple_physical_refinement/engine.py',
        'experiments/triple_physical_refinement/inputs.json']
    manifest={p:sha(ROOT/p) for p in files};jobs=[]
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for name in ['source0','actual','source1']:
        print('START',name,flush=True)
        with (HERE/(name+'.log')).open('w',encoding='utf-8') as log:
            try:
                p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--case',name],
                    cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=150)
                status=dict(name=name,exit_code=p.returncode,watchdog=False)
            except subprocess.TimeoutExpired:status=dict(name=name,exit_code=None,watchdog=True)
        jobs.append(status);(HERE/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
        print('DONE',status,flush=True)
    assert all(sha(ROOT/p)==h for p,h in manifest.items())

if __name__=='__main__':
    if len(sys.argv)>1:worker(sys.argv[2])
    else:main()
