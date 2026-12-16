from concurrent.futures import ProcessPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,random,threading,time
from pathlib import Path
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/triple_h5_joint/run.py'
spec=importlib.util.spec_from_file_location('h5_base',HP);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
enc=old.enc;MASKS=old.MASKS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def comparisons(last):
    fixed=[c for c in range(9) if last[c]==c];moving=[c for c in range(9) if last[c]!=c]
    assert len(moving)==3
    groups=[[c for c in fixed if c<3],[c for c in fixed if c>=3]]
    pairs=[(a,b) for g in groups for a,b in zip(g,g[1:])]
    if all(c<3 for c in moving) or all(c>=3 for c in moving):pairs.extend((moving[0],c) for c in moving[1:])
    return pairs
def attach(model,last):
    top=model['top'];extra=[];chains=[]
    for a,b in comparisons(last):
        eq=[]
        for i in range(85):top+=1;eq.append(top)
        extra.append([eq[0]])
        for i in range(84):
            x,y=model['bits'][i][a],model['bits'][i][b];e,f=eq[i:i+2]
            extra.extend([[-e,-x,y],[-f,e],[-f,-x,y],[-f,x,-y],[-e,-x,-y,f],[-e,x,y,f]])
        chains.append(dict(a=a,b=b,eq=eq))
    model['top']=top;model['clauses'].extend(extra);model['lex_chains']=chains
    return model
def admissible(chart,last):
    col=[tuple((m>>c)&1 for m in chart) for c in range(9)]
    return all(col[a]<=col[b] for a,b in comparisons(last))
def canonical(chart,actions):
    last=actions[-1];h=list(range(9));fixed=[c for c in range(9) if last[c]==c]
    col=[tuple((m>>c)&1 for m in chart) for c in range(9)]
    for root in (True,False):
        group=[c for c in fixed if (c<3)==root]
        for source,target in zip(sorted(group,key=lambda c:col[c]),group):h[source]=target
    moving=[c for c in range(9) if last[c]!=c]
    if all(c<3 for c in moving) or all(c>=3 for c in moving):
        least=min(moving,key=lambda c:col[c]);power=0;x=least
        while x!=moving[0]:x=last[x];power+=1
        for c in moving:
            x=c
            for _ in range(power):x=last[x]
            h[c]=x
    assert set(h[:3])=={0,1,2} and all(h[last[c]]==last[h[c]] for c in range(9))
    newchart=[old.image(m,h) for m in chart];newactions=[]
    for p in actions:
        q=[None]*9
        for c in range(9):q[h[c]]=h[p[c]]
        newactions.append(q)
    assert admissible(newchart,last)
    return newchart,newactions
def fixture(seed,last):
    rng=random.Random(seed);chart=[7]+rng.sample(MASKS[1:],83);index={m:i for i,m in enumerate(chart)}
    unseen=set(MASKS);cycles=[]
    while unseen:
        start=min(unseen);cycle=[];x=start
        while x not in cycle:cycle.append(x);unseen.remove(x);x=old.image(x,last)
        cycles.append(cycle)
    fixed=[c[0] for c in cycles if len(c)==1 and c[0]!=7];assert len(fixed)>=20
    stutter={index[x]:index[x] for x in rng.sample(fixed,10)}
    moving=[c for c in cycles if len(c)==3 and 7 not in c];rng.shuffle(moving)
    for cycle,length in zip(moving,(3,2,2)):
        for x,y in zip(cycle[:length-1],cycle[1:length]):stutter[index[x]]=index[y]
    actions=[rng.sample(range(9),9) for _ in range(3)]+[last];maps=[]
    for size,p in zip((27,28,22),actions):maps.append({x:index[old.image(chart[x],p)] for x in rng.sample(range(84),size)})
    chart,actions=canonical(chart,actions)
    return dict(seed=seed,chart=chart,actions=actions,maps=maps+[stutter])
def solve(task):
    name,maps,last,seconds=task;start=time.monotonic();model=attach(enc.build(9,maps,last),last)
    raw=enc.dimacs(model)
    with gzip.open(HERE/(name+'.cnf.gz'),'wb') as f:f.write(raw)
    construction=time.monotonic()-start
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True) as solver:
        timer=threading.Timer(seconds,solver.interrupt);begin=time.monotonic();timer.start()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        rec=dict(name=name,last=last,status='SAT' if got else 'UNSAT_UNCERTIFIED' if got is False else 'UNKNOWN',
                 construction_seconds=construction,solve_seconds=time.monotonic()-begin,statistics=solver.accum_stats(),
                 variables=model['top'],clauses=len(model['clauses']),cnf_sha256=hashlib.sha256(raw).hexdigest(),lex_comparisons=comparisons(last))
        if got:
            assignment=solver.get_model();signed=set(assignment)
            assert all(any(l in signed for l in clause) for clause in model['clauses'])
            chart=[MASKS[next(i for i,v in enumerate(row) if v in signed)] for row in model['q']]
            actions=[[next(b for b,v in enumerate(row) if v in signed) for row in g] for g in model['generators']]+[last]
            w=dict(chart=chart,actions=actions);old.check_witness(maps,w);assert admissible(chart,last);rec['witness']=w
            (HERE/(name+'.model.json')).write_text(json.dumps(assignment)+'\n');rec['model_sha256']=sha(HERE/(name+'.model.json'))
        elif got is False:
            proof=solver.get_proof();(HERE/(name+'.drup')).write_text('\n'.join(proof)+'\n');rec['proof_sha256']=sha(HERE/(name+'.drup'))
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n')
    print(name,rec['status'],round(rec['solve_seconds'],3),rec['statistics'],flush=True);return rec
def main():
    previous=json.loads((ROOT/'experiments/triple_h5_joint/result.json').read_bytes());inputs=json.loads((ROOT/'experiments/triple_h5_joint/inputs.json').read_bytes())
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=old.transport(rows);assert actual==[{int(k):v for k,v in m.items()} for m in inputs['actual']]
    cases={i:inputs['cases'][i] for i in (0,2,4,7)}
    sources=[fixture(797000+i,cases[c]) for i,c in enumerate((0,7))]
    for src in sources:
        old.check_witness(src['maps'],src);model=attach(enc.build(9,src['maps'],src['actions'][-1]),src['actions'][-1])
        # Encoder's base assignment helper leaves new lex auxiliaries false;
        # reconstruct their exact prefix-equality definitions before checking.
        values=set(enc.assignment(model,src['chart'],src['actions']))
        for chain in model['lex_chains']:
            equal=True
            for i,e in enumerate(chain['eq']):
                values.discard(e);values.discard(-e);values.add(e if equal else -e)
                if i<84:equal&=((src['chart'][i]>>chain['a'])&1)==((src['chart'][i]>>chain['b'])&1)
        assert all(any(l in values for l in c) for c in model['clauses'])
    (HERE/'inputs.json').write_text(json.dumps(dict(actual=actual,cases=cases,sources=sources),indent=2)+'\n')
    # Run independent gauge/truth-table calibration before the unknown fits.
    spec=importlib.util.spec_from_file_location('centralizer_calibration',HERE/'calibrate.py');cal=importlib.util.module_from_spec(spec);spec.loader.exec_module(cal)
    calibration=cal.run(cases);(HERE/'calibration.json').write_text(json.dumps(calibration,indent=2)+'\n')
    with ProcessPoolExecutor(max_workers=16) as pool:
        recovered=list(pool.map(solve,[(f'source{i}',src['maps'],src['actions'][-1],20) for i,src in enumerate(sources)]))
        records=list(pool.map(solve,[(f'actual{i}',actual,last,60) for i,last in cases.items()])) if all(r['status']=='SAT' for r in recovered) else []
    paths=[ROOT/'data/corpus.json',HP,old.EP,ROOT/'experiments/triple_h5_joint/result.json',ROOT/'experiments/triple_h5_joint/audit.json',HERE/'PLAN.md',HERE/'run.py',HERE/'calibrate.py',HERE/'calibration.json',HERE/'inputs.json']
    result=dict(sources=recovered,actual=records,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},max_workers=16)
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',flush=True)
if __name__=='__main__':main()
