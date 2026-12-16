from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,random,threading,time
from pathlib import Path
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
EP=ROOT/'experiments/triple_action_cnf/encoding.py'
spec=importlib.util.spec_from_file_location('triple_h5_encoding',EP);enc=importlib.util.module_from_spec(spec);spec.loader.exec_module(enc)
MASKS=[sum(1<<x for x in t) for t in itertools.combinations(range(9),3)]
WINDOWS=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29,57,'E2',34),('E1',34,50,'W1',34)]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def image(mask,p):return sum(1<<p[c] for c in range(len(p)) if mask>>c&1)
def transport(rows):
    paths={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;paths[n]=[]
        for c in row:
            target=loc[c];paths[n].append((blank,target));loc[c],blank=blank,target
    maps=[]
    for a,s,e,b,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(paths[a][s+k],paths[b][t+k]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    return maps
def fixture(seed):
    rng=random.Random(seed);chart=[7]+rng.sample(MASKS[1:],83);index={m:i for i,m in enumerate(chart)}
    last=[1,2,3,0,4,5,6,7,8];unseen=set(MASKS);cycles=[]
    while unseen:
        start=min(unseen);cycle=[];x=start
        while x not in cycle:cycle.append(x);unseen.remove(x);x=image(x,last)
        cycles.append(cycle)
    fixed=[c[0] for c in cycles if len(c)==1];assert len(fixed)==10
    moving=[c for c in cycles if len(c)>=3 and 7 not in c];rng.shuffle(moving)
    stutter={index[x]:index[x] for x in fixed}
    for cycle,length in zip(moving,(3,2,2)):
        for x,y in zip(cycle[:length-1],cycle[1:length]):stutter[index[x]]=index[y]
    assert len(stutter)==14
    actions=[rng.sample(range(9),9) for _ in range(3)]+[last];maps=[]
    for size,p in zip((27,28,22),actions):
        domain=rng.sample(range(84),size);maps.append({x:index[image(chart[x],p)] for x in domain})
    return dict(seed=seed,chart=chart,actions=actions,maps=maps+[stutter])
def check_witness(maps,w):
    chart=w['chart'];assert chart[0]==7 and sorted(chart)==sorted(MASKS)
    for m,p in zip(maps,w['actions']):
        assert sorted(p)==list(range(9))
        assert all(image(chart[x],p)==chart[y] for x,y in m.items())
def solve(task):
    name,maps,last,seconds=task;start=time.monotonic();model=enc.build(9,maps,last)
    raw=enc.dimacs(model)
    with gzip.open(HERE/(name+'.cnf.gz'),'wb') as f:f.write(raw)
    construction=time.monotonic()-start
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
        timer=threading.Timer(seconds,solver.interrupt);begin=time.monotonic();timer.start()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        rec=dict(name=name,status='SAT' if got else 'UNSAT_UNCERTIFIED' if got is False else 'UNKNOWN',
                 construction_seconds=construction,solve_seconds=time.monotonic()-begin,statistics=solver.accum_stats(),
                 variables=model['top'],clauses=len(model['clauses']),cnf_sha256=hashlib.sha256(raw).hexdigest(),last=last)
        if got:
            assignment=solver.get_model();signed=set(assignment)
            assert all(any(l in signed for l in clause) for clause in model['clauses'])
            chart=[MASKS[next(i for i,v in enumerate(row) if v in signed)] for row in model['q']]
            actions=[[next(b for b,v in enumerate(row) if v in signed) for row in g] for g in model['generators']]+[last]
            witness=dict(chart=chart,actions=actions);check_witness(maps,witness);rec['witness']=witness
            (HERE/(name+'.model.json')).write_text(json.dumps(assignment)+'\n')
            rec['model_sha256']=sha(HERE/(name+'.model.json'))
        elif got is False:
            proof=solver.get_proof();(HERE/(name+'.drup')).write_text('\n'.join(proof)+'\n');rec['proof_sha256']=sha(HERE/(name+'.drup'))
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n')
    print(name,rec['status'],round(rec['solve_seconds'],3),rec['statistics'],flush=True)
    return rec
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=transport(rows);assert list(map(len,actual))==[27,28,22,14]
    oldpath=ROOT/'experiments/triple_action_cnf/result.json';old=json.loads(oldpath.read_bytes());cases=old['phases'][0]['cases'];assert len(cases)==9
    sources=[fixture(796000+i) for i in range(2)]
    for src in sources:
        check_witness(src['maps'],src)
        model=enc.build(9,src['maps'],src['actions'][-1]);assignment=set(enc.assignment(model,src['chart'],src['actions']))
        assert all(any(l in assignment for l in c) for c in model['clauses'])
    inputs=dict(actual=actual,sources=sources,cases=cases,windows=WINDOWS)
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    recovered=[solve((f'source{i}',src['maps'],src['actions'][-1],20)) for i,src in enumerate(sources)]
    records=[]
    if all(r['status']=='SAT' for r in recovered):
        with ThreadPoolExecutor(max_workers=16) as pool:records=list(pool.map(solve,[(f'actual{i}',actual,last,40) for i,last in enumerate(cases)]))
    paths=[ROOT/'data/corpus.json',EP,oldpath,HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']
    result=dict(sources=recovered,actual=records,actual_status='SAT_GEOMETRY' if any(r['status']=='SAT' for r in records) else 'UNRESOLVED',
                hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},max_workers=16)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('DONE',result['actual_status'],flush=True)
if __name__=='__main__':main()
