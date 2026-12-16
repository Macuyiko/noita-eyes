from concurrent.futures import ProcessPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,random,threading,time
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HP=ROOT/'experiments/output_clock_coloring/run.py'
sp=importlib.util.spec_from_file_location('clock_coloring',HP);old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
CAPS=(37,45,55);K=7
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def directed(rows,skip=0):return sorted({(r[i],r[i+1])for r in rows.values()for i in range(skip,len(r)-1)})
def encode(n,k,edges,cap,anchor):
    undirected=sorted({tuple(sorted(e))for e in edges});clauses=old.encode(n,undirected,k,anchor);top=n*k
    avail=[]
    for s in range(k):
        row=[]
        for d in range(n):top+=1;row.append(top)
        avail.append(row)
    for s in range(k):
        for c in range(n):clauses.append([-1-c*k-s,-avail[s][c]])
        for c,d in edges:clauses.append([-1-c*k-s,avail[s][d]])
    counters=[]
    for s in range(k):
        grid=[]
        for i in range(n+1):
            row=[]
            for j in range(cap+2):top+=1;row.append(top)
            grid.append(row)
        for i in range(n+1):clauses.append([grid[i][0]])
        for j in range(1,cap+2):clauses.append([-grid[0][j]])
        for i in range(1,n+1):
            for j in range(1,cap+2):
                a,b,c,z=grid[i-1][j],avail[s][i-1],grid[i-1][j-1],grid[i][j]
                clauses.extend([[-a,z],[-b,-c,z],[-z,a,b],[-z,a,c]])
        clauses.append([-grid[n][cap+1]]);counters.append(grid)
    return dict(top=top,clauses=clauses,avail=avail,counters=counters)
def source(shape,seed):
    rng=random.Random(seed);h=[i%K for i in range(83)];rng.shuffle(h)
    tables=[rng.sample([c for c in range(83)if h[c]!=s],37)for s in range(K)]
    commands={};rows={}
    for n,row in shape.items():
        s=0;word=[rng.randrange(37)for _ in row];out=[]
        for p in word:c=tables[s][p];out.append(c);s=h[c]
        commands[n]=word;rows[n]=out
    return dict(seed=seed,h=h,tables=tables,commands=commands,full=rows,reset=0)
def solve(task):
    name,rows,skip,cap,seconds=task;edges=directed(rows,skip);und=sorted({tuple(sorted(e))for e in edges});anchor,_=old.bounds(83,und)
    begin=time.monotonic();model=encode(83,K,edges,cap,anchor)
    raw=('p cnf '+str(model['top'])+' '+str(len(model['clauses']))+'\n'+''.join(' '.join(map(str,c))+' 0\n'for c in model['clauses'])).encode()
    with gzip.open(HERE/(name+'.cnf.gz'),'wb')as f:f.write(raw)
    build=time.monotonic()-begin
    with Solver(name='g4',bootstrap_with=model['clauses'],with_proof=True)as solver:
        timer=threading.Timer(seconds,solver.interrupt);start=time.monotonic();timer.start()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        rec=dict(name=name,skip=skip,cap=cap,anchor=anchor,build_seconds=build,status='SAT'if got else 'UNSAT_UNCERTIFIED'if got is False else 'UNKNOWN',
                 seconds=time.monotonic()-start,statistics=solver.accum_stats(),variables=model['top'],clauses=len(model['clauses']),cnf_sha256=hashlib.sha256(raw).hexdigest())
        if got:
            values=solver.get_model();signed=set(values);assert all(any(l in signed for l in c)for c in model['clauses'])
            h=[next(s for s in range(K)if 1+c*K+s in signed)for c in range(83)]
            av=[sorted({d for c,d in edges if h[c]==s})for s in range(K)]
            assert max(map(len,av))<=cap and all(h[d]!=s for s,row in enumerate(av)for d in row)
            rec['partition']=h;rec['availability']=av
            (HERE/(name+'.model.json')).write_text(json.dumps(values)+'\n');rec['model_sha256']=sha(HERE/(name+'.model.json'))
        elif got is False:
            (HERE/(name+'.drup')).write_text('\n'.join(solver.get_proof())+'\n');rec['proof_sha256']=sha(HERE/(name+'.drup'))
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n');print(name,rec['status'],round(rec['seconds'],3),rec['statistics'],flush=True);return rec
def calibration():
    # Exhaust all small color partitions versus the full emitted-output cost.
    rng=random.Random(800900);records=[]
    for j in range(24):
        n=4;k=2;edges=[e for e in itertools.permutations(range(n),2)if rng.randrange(3)==0]
        cap=1+j%3;und=sorted({tuple(sorted(e))for e in edges});anchor,_=old.bounds(n,und)
        if len(anchor)>k:anchor=anchor[:k] # valid smaller clique; no hidden exclusion.
        expected=any(all(h[c]!=h[d]for c,d in edges)and all(len({d for c,d in edges if h[c]==s})<=cap for s in range(k))for h in itertools.product(range(k),repeat=n))
        model=encode(n,k,edges,cap,anchor)
        with Solver(name='g4',bootstrap_with=model['clauses'])as solver:got=solver.solve()
        assert got==expected;records.append(dict(n=n,k=k,edges=edges,cap=cap,anchor=anchor,expected=expected))
    return records
def main():
    (HERE/'calibration.json').write_text(json.dumps(calibration(),indent=2)+'\n')
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    sources=[source(rows,800000+i)for i in range(2)]
    for src in sources:
        edges=directed(src['full']);av=[{d for c,d in edges if src['h'][c]==s}for s in range(K)]
        assert max(map(len,av))<=37 and all(src['h'][d]!=s for s,row in enumerate(av)for d in row)
    (HERE/'inputs.json').write_text(json.dumps(dict(sources=sources,caps=CAPS),indent=2)+'\n')
    with ProcessPoolExecutor(max_workers=16)as pool:
        recovered=list(pool.map(solve,[(f'source{i}_{cap}',src['full'],0,cap,20)for cap in CAPS for i,src in enumerate(sources)]))
        admitted=[cap for cap in CAPS if all(r['status']=='SAT'for r in recovered if r['cap']==cap)]
        actual=list(pool.map(solve,[(f'{name}_{cap}',rows,skip,cap,20)for cap in admitted for name,skip in [('full',0),('body',1)]]))
    paths=[ROOT/'data/corpus.json',HP,HERE/'PLAN.md',HERE/'run.py',HERE/'calibration.json',HERE/'inputs.json']
    result=dict(sources=recovered,admitted_caps=admitted,actual=actual,max_workers=16,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE caps',admitted,flush=True)
if __name__=='__main__':main()
