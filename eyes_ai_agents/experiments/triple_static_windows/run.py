import gzip,hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def worker(name):
    import pycryptosat
    enc=module('enc','experiments/incremental_triple_words/encoding.py')
    ker=module('ker','experiments/triple_window_kernel/kernel.py')
    engine=module('engine','experiments/triple_physical_refinement/engine.py')
    data=json.loads((HERE/'inputs.json').read_bytes())['datasets'][name]
    rows=data['full'];traces=engine.paths(rows);maps=engine.maps_from(traces)
    before=time.monotonic();model=enc.build(9,maps,data['last']);base_top=model['top']
    assumptions=[v if i!=1 else -v for i,v in enumerate(model['selectors'])]
    base=enc.dimacs(model)
    with gzip.open(HERE/(name+'_base.cnf.gz'),'wb') as f:f.write(base)
    truth=None;heads={}
    if 'truth' in data:
        supplied=data['truth'];signed=enc.assignment(model,supplied['chart'],supplied['actions'],context=1)
        truth=[False]+[v>0 for v in signed]
        rename={int(k):v for k,v in supplied['rename'].items()}
        for n,path in traces.items():
            head=[rename[c] for c in range(9)];h=[]
            for _,token in path:
                h.append(head[:]);mask=supplied['chart'][token]
                head=[c for c in head if mask>>c&1]+[c for c in head if not mask>>c&1]
            heads[n]=h
    windows=[];clauses=model['clauses'][:];top=base_top
    for n,path in traces.items():
        for start in range(len(path)-4):
            tokens=[t for _,t in path[start:start+5]]
            x=[model['bits'][t] for t in tokens]
            assert max(v for row in x for v in row)<=top
            k=ker.build(input_vars=x,start_var=top,cardinality=False)
            assert k['top']-top==126 and len(k['clauses'])==1600
            windows.append(dict(panel=n,start=start,tokens=tokens,start_variable=top+1))
            if truth is not None:
                truth.extend([False]*126);head=heads[n][start+4]
                for p,c in enumerate(head):
                    truth[k['y'][p][c]]=True
                    for bit,token in enumerate(tokens[:-1]):truth[k['score'][p][bit]]=bool(supplied['chart'][token]>>c&1)
                    truth[k['selected'][p]]=bool(supplied['chart'][tokens[-1]]>>c&1)
                assert all(any(truth[abs(v)]==(v>0) for v in clause) for clause in k['clauses'])
            clauses.extend(k['clauses']);top=k['top']
    assert len(windows)==1000 and top==base_top+126000
    if truth is not None:assert all(any(truth[abs(v)]==(v>0) for v in c) for c in clauses)
    # Stream formula text to avoid making a second full in-memory clause list.
    digest=hashlib.sha256()
    with gzip.open(HERE/(name+'.cnf.gz'),'wb') as f:
        header=f'p cnf {top} {len(clauses)}\n'.encode();f.write(header);digest.update(header)
        for clause in clauses:
            line=(' '.join(map(str,clause))+' 0\n').encode();f.write(line);digest.update(line)
    compile_seconds=time.monotonic()-before
    solver=pycryptosat.Solver(threads=16,verbose=1);begin=time.monotonic();solver.add_clauses(clauses)
    load_seconds=time.monotonic()-begin
    out=dict(name=name,base_top=base_top,variables=top,base_clauses=len(model['clauses']),clauses=len(clauses),
        windows=windows,formula_sha256=digest.hexdigest(),base_sha256=hashlib.sha256(base).hexdigest(),
        compile_seconds=compile_seconds,load_seconds=load_seconds,assumptions=assumptions,
        supplied_true_assignment_retained=truth is not None)
    def save():(HERE/(name+'_result.json')).write_text(json.dumps(out,indent=2)+'\n')
    save();print('SOLVE',name,'variables',top,'clauses',len(clauses),'compile',compile_seconds,'load',load_seconds,flush=True)
    begin=time.monotonic();sat,solution=solver.solve(assumptions=assumptions,time_limit=100)
    out['native_seconds']=time.monotonic()-begin
    out['status']='SAT_LOCAL_GEOMETRY' if sat else 'UNSAT_UNCERTIFIED' if sat is False else 'UNKNOWN'
    if sat:
        assert all(any(solution[abs(v)]==(v>0) for v in c) for c in clauses)
        chart=[engine.M[next(i for i,v in enumerate(row) if solution[v])] for row in model['q']]
        actions=[[next(i for i,v in enumerate(row) if solution[v]) for row in g] for g in model['generators']]+[data['last']]
        engine.validate_chart(chart,actions,maps)
        witness=dict(chart=chart,actions=actions,signed_model=[i if solution[i] else -i for i in range(1,top+1)])
        (HERE/(name+'_model.json')).write_text(json.dumps(witness)+'\n')
        out['model_sha256']=sha(HERE/(name+'_model.json'))
        start=time.monotonic();out['physical']=engine.frames(chart,rows,traces)
        out['physical_seconds']=time.monotonic()-start
    save();print('FINISHED',name,out['status'],out['native_seconds'],out.get('physical',{}).get('status'),flush=True)

def main():
    data=json.loads((ROOT/'experiments/triple_physical_refinement/inputs.json').read_bytes())
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert data['datasets']['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
    (HERE/'inputs.json').write_text(json.dumps(data,indent=2)+'\n')
    files=['data/corpus.json','experiments/triple_physical_refinement/inputs.json',
        'experiments/incremental_triple_words/encoding.py','experiments/triple_window_kernel/kernel.py',
        'experiments/triple_window_kernel/check.py','experiments/triple_physical_refinement/engine.py',
        'experiments/triple_static_windows/PLAN.md','experiments/triple_static_windows/run.py',
        'experiments/triple_static_windows/inputs.json']
    manifest={p:sha(ROOT/p) for p in files};(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    jobs=[]
    for name in ['source0','actual','source1']:
        print('START',name,flush=True)
        with (HERE/(name+'.log')).open('w',encoding='utf-8') as log:
            try:
                p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--case',name],cwd=ROOT,
                    stdout=log,stderr=subprocess.STDOUT,timeout=180)
                record=dict(name=name,exit_code=p.returncode,watchdog=False)
            except subprocess.TimeoutExpired:record=dict(name=name,exit_code=None,watchdog=True)
        jobs.append(record);(HERE/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print('DONE',record,flush=True)
    assert all(sha(ROOT/p)==h for p,h in manifest.items())

if __name__=='__main__':
    if len(sys.argv)>1:worker(sys.argv[2])
    else:main()
