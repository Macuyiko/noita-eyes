import gzip,hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/triple_static_windows'
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def links(meta):
    selection={(w['panel'],w['start']+4):[w['start_variable']+117+j for j in range(9)] for w in meta['windows']}
    pairs=[];clauses=[]
    for wi in [0,2,3]:
        a,s,e,b,t=W[wi]
        for k in range(e-s):
            x,y=selection[a,s+k],selection[b,t+k]
            pairs.append(dict(word=wi,left=[a,s+k],right=[b,t+k],left_vars=x,right_vars=y))
            for v,z in zip(x,y):clauses.extend([[-v,z],[v,-z]])
    assert len(pairs)==80 and len(clauses)==1440
    return pairs,clauses

def worker(name):
    import pycryptosat
    data=json.loads((HERE/'inputs.json').read_bytes())['datasets'][name]
    meta=json.loads((OLD/(name+'_result.json')).read_bytes());pairs,new=links(meta)
    if 'truth' in data:
        source=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes())[int(name[-1])]
        import itertools
        allowed=[p for p in itertools.combinations(range(9),3) if p not in {(0,1,2),(0,1,3),(0,3,4),(3,4,5)}]
        for pair in pairs:
            a,i=pair['left'];b,j=pair['right'];assert source['inputs'][a][i]==source['inputs'][b][j]
            p=allowed[source['inputs'][a][i]];values={v:(k in p) for k,v in enumerate(pair['left_vars'])}
            values.update({v:(k in p) for k,v in enumerate(pair['right_vars'])})
            assert all(values[x]==values[y] for x,y in zip(pair['left_vars'],pair['right_vars']))
    solver=pycryptosat.Solver(threads=16,verbose=1);before=time.monotonic();digest=hashlib.sha256();old_digest=hashlib.sha256()
    with gzip.open(OLD/(name+'.cnf.gz'),'rb') as src,gzip.open(HERE/(name+'.cnf.gz'),'wb') as dst:
        header=src.readline();old_digest.update(header)
        expected=f"p cnf {meta['variables']} {meta['clauses']+1440}\n".encode();dst.write(expected);digest.update(expected)
        batch=[];count=0
        for line in src:
            old_digest.update(line);dst.write(line);digest.update(line)
            clause=list(map(int,line.split()));assert clause.pop()==0;batch.append(clause);count+=1
            if len(batch)==10000:solver.add_clauses(batch);batch=[]
        if batch:solver.add_clauses(batch)
        assert count==meta['clauses'] and old_digest.hexdigest()==meta['formula_sha256']
        for clause in new:
            line=(' '.join(map(str,clause))+' 0\n').encode();dst.write(line);digest.update(line)
        solver.add_clauses(new)
    out=dict(name=name,variables=meta['variables'],clauses=meta['clauses']+1440,base_formula_sha256=meta['formula_sha256'],
        formula_sha256=digest.hexdigest(),pairs=pairs,new_clauses=new,load_compile_seconds=time.monotonic()-before,
        assumptions=meta['assumptions'],source_true_inputs_retained='truth' in data)
    def save():(HERE/(name+'_result.json')).write_text(json.dumps(out,indent=2)+'\n')
    save();print('SOLVE',name,'new equations',720,'vars',out['variables'],'clauses',out['clauses'],flush=True)
    before=time.monotonic();sat,solution=solver.solve(assumptions=meta['assumptions'],time_limit=100)
    out['native_seconds']=time.monotonic()-before
    out['status']='SAT_LOCAL_SELECTOR_MODEL' if sat else 'UNSAT_UNCERTIFIED' if sat is False else 'UNKNOWN'
    if sat:
        with gzip.open(HERE/(name+'.cnf.gz'),'rb') as f:
            next(f)
            for line in f:
                clause=list(map(int,line.split()))[:-1];assert any(solution[abs(v)]==(v>0) for v in clause)
        path=ROOT/'experiments/triple_physical_refinement/engine.py';spec=importlib.util.spec_from_file_location('engine',path)
        engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
        chart=[engine.M[next(i for i in range(84) if solution[1+84*t+i])] for t in range(84)]
        actions=[[next(b for b in range(9) if solution[7813+81*j+9*a+b]) for a in range(9)] for j in range(3)]+[data['last']]
        traces=engine.paths(data['full']);engine.validate_chart(chart,actions,engine.maps_from(traces))
        witness=dict(chart=chart,actions=actions,signed_model=[i if solution[i] else -i for i in range(1,out['variables']+1)])
        p=HERE/(name+'_model.json');p.write_text(json.dumps(witness)+'\n');out['model_sha256']=sha(p)
        out['physical']=engine.frames(chart,data['full'],traces)
    save();print('FINISHED',name,out['status'],out['native_seconds'],out.get('physical',{}).get('status'),flush=True)

def main():
    data=json.loads((OLD/'inputs.json').read_bytes());corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert data['datasets']['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
    (HERE/'inputs.json').write_text(json.dumps(data,indent=2)+'\n')
    paths=['data/corpus.json','experiments/triple_static_windows/inputs.json','experiments/triple_static_windows/audit.json',
        'experiments/moving_triple_blank/sources.json','experiments/triple_physical_refinement/engine.py',
        'experiments/triple_static_windows/check.py','experiments/triple_window_kernel/check.py',
        'experiments/triple_physical_refinement/check.py','experiments/triple_window_selectors/PLAN.md',
        'experiments/triple_window_selectors/run.py','experiments/triple_window_selectors/inputs.json']
    for name in ['source0','actual','source1']:
        paths.extend([f'experiments/triple_static_windows/{name}_result.json',f'experiments/triple_static_windows/{name}.cnf.gz'])
    manifest={p:sha(ROOT/p) for p in paths};(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    jobs=[]
    for name in ['source0','actual','source1']:
        print('START',name,flush=True)
        with (HERE/(name+'.log')).open('w',encoding='utf-8') as log:
            try:
                p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--case',name],cwd=ROOT,
                    stdout=log,stderr=subprocess.STDOUT,timeout=180)
                result=dict(name=name,exit_code=p.returncode,watchdog=False)
            except subprocess.TimeoutExpired:result=dict(name=name,exit_code=None,watchdog=True)
        jobs.append(result);(HERE/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print('DONE',result,flush=True)
    assert all(sha(ROOT/p)==h for p,h in manifest.items())

if __name__=='__main__':
    if len(sys.argv)>1:worker(sys.argv[2])
    else:main()
