from concurrent.futures import ProcessPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,random,threading,time
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/triple_h5_joint/run.py'
sp=importlib.util.spec_from_file_location('h5_base',HP);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base)
FP=ROOT/'experiments/triple_h5_centralizer/run.py'
sp=importlib.util.spec_from_file_location('fixture_base',FP);fixtures=importlib.util.module_from_spec(sp);sp.loader.exec_module(fixtures)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sign(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def parity(model,odd):
    top=model['top'];specs=[]
    for g in model['generators']:
        inversions=[]
        for a,b in itertools.combinations(range(len(g)),2):
            top+=1;v=top;inversions.append((a,b,v))
            for x in range(len(g)):
                for y in range(len(g)):
                    if x!=y:model['clauses'].append([-g[a][x],-g[b][y],v if x>y else -v])
        top+=1;start=top;model['clauses'].append([-start]);chain=[start]
        for a,b,v in inversions:
            x=chain[-1];y=v;top+=1;z=top;chain.append(z)
            model['clauses'].extend([[-x,-y,-z],[x,y,-z],[x,-y,z],[-x,y,z]])
        model['clauses'].append([chain[-1] if odd else -chain[-1]])
        specs.append(dict(inversions=inversions,chain=chain))
    model['top']=top;model['parity_specs']=specs;return model
def fixture(seed,last,odd):
    src=fixtures.fixture(seed,last)
    for j,p in enumerate(src['actions'][:-1]):
        if sign(p)!=odd:p[-1],p[-2]=p[-2],p[-1]
        index={m:i for i,m in enumerate(src['chart'])}
        src['maps'][j]={x:index[base.image(src['chart'][x],p)] for x in src['maps'][j]}
    assert all(sign(p)==odd for p in src['actions'][:-1]) and sign(last)==0
    return src
def solve(task):
    name,maps,last,odd,seconds=task;start=time.monotonic();model=parity(base.enc.build(9,maps,last),odd)
    raw=base.enc.dimacs(model)
    with gzip.open(HERE/(name+'.cnf.gz'),'wb') as f:f.write(raw)
    construction=time.monotonic()-start
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
        timer=threading.Timer(seconds,solver.interrupt);begin=time.monotonic();timer.start()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        rec=dict(name=name,last=last,odd=odd,status='SAT' if got else 'UNSAT_UNCERTIFIED' if got is False else 'UNKNOWN',construction_seconds=construction,
                 seconds=time.monotonic()-begin,statistics=solver.accum_stats(),variables=model['top'],clauses=len(model['clauses']),cnf_sha256=hashlib.sha256(raw).hexdigest())
        if got:
            values=solver.get_model();signed=set(values);assert all(any(l in signed for l in c) for c in model['clauses'])
            chart=[base.MASKS[next(i for i,v in enumerate(row) if v in signed)] for row in model['q']]
            actions=[[next(b for b,v in enumerate(row) if v in signed) for row in g] for g in model['generators']]+[last]
            witness=dict(chart=chart,actions=actions);base.check_witness(maps,witness);assert all(sign(p)==odd for p in actions[:-1]);rec['witness']=witness
            (HERE/(name+'.model.json')).write_text(json.dumps(values)+'\n');rec['model_sha256']=sha(HERE/(name+'.model.json'))
        elif got is False:
            (HERE/(name+'.drup')).write_text('\n'.join(solver.get_proof())+'\n');rec['proof_sha256']=sha(HERE/(name+'.drup'))
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n');print(name,rec['status'],round(rec['seconds'],3),rec['statistics'],flush=True);return rec
def check_given(src,odd):
    model=parity(base.enc.build(9,src['maps'],src['actions'][-1]),odd);selected=set(base.enc.assignment(model,src['chart'],src['actions']))
    def put(v,b):selected.discard(v);selected.discard(-v);selected.add(v if b else -v)
    for p,spec in zip(src['actions'],model['parity_specs']):
        put(spec['chain'][0],False);acc=False
        for (a,b,v),z in zip(spec['inversions'],spec['chain'][1:]):
            inv=p[a]>p[b];put(v,inv);acc^=inv;put(z,acc)
    assert all(any(l in selected for l in c) for c in model['clauses'])
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=base.transport(rows);old=json.loads((ROOT/'experiments/triple_h5_joint/inputs.json').read_bytes());cases={i:old['cases'][i] for i in (0,2,4,7)}
    sources={f'{mode}_source{j}':fixture(798000+100*mode+j,cases[c],mode) for mode in (0,1) for j,c in enumerate((0,7))}
    for name,src in sources.items():base.check_witness(src['maps'],src);check_given(src,int(name[0]))
    (HERE/'inputs.json').write_text(json.dumps(dict(actual=actual,cases=cases,sources=sources),indent=2)+'\n')
    # Independent small semantic/recipe calibration before unknown fits.
    sp=importlib.util.spec_from_file_location('parity_calibration',HERE/'calibrate.py');cal=importlib.util.module_from_spec(sp);sp.loader.exec_module(cal)
    (HERE/'calibration.json').write_text(json.dumps(cal.run(),indent=2)+'\n')
    with ProcessPoolExecutor(max_workers=16) as pool:
        recovered=list(pool.map(solve,[(name,src['maps'],src['actions'][-1],int(name[0]),20) for name,src in sources.items()]))
        admitted=[mode for mode in (0,1) if all(r['status']=='SAT' for r in recovered if r['odd']==mode)]
        records=list(pool.map(solve,[(f'{mode}_actual{i}',actual,last,mode,40) for mode in admitted for i,last in cases.items()]))
    paths=[ROOT/'data/corpus.json',HP,FP,base.EP,ROOT/'experiments/triple_h5_joint/audit.json',HERE/'PLAN.md',HERE/'run.py',HERE/'calibrate.py',HERE/'calibration.json',HERE/'inputs.json']
    result=dict(sources=recovered,admitted_modes=admitted,actual=records,max_workers=16,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE modes',admitted,flush=True)
if __name__=='__main__':main()
