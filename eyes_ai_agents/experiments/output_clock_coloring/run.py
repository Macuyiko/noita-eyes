from concurrent.futures import ProcessPoolExecutor
import gzip,hashlib,itertools,json,random,threading,time
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def graph(rows,skip=0):
    occurrences={}
    for name,row in rows.items():
        for i in range(skip,len(row)-1):
            a,b=row[i:i+2];assert a!=b;edge=tuple(sorted((a,b)))
            occurrences.setdefault(edge,[]).append([name,i,i+1])
    return sorted(occurrences),occurrences
def bounds(n,edges):
    adj=[set() for _ in range(n)]
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    best=[]
    for root in range(n):
        clique=[root];possible=adj[root].copy()
        while possible:
            x=max(possible,key=lambda x:(len(adj[x]&possible),len(adj[x]),-x));clique.append(x);possible&=adj[x]
        if len(clique)>len(best):best=clique
    colors={}
    while len(colors)<n:
        v=max((v for v in range(n) if v not in colors),key=lambda v:(len({colors[w] for w in adj[v] if w in colors}),len(adj[v]),-v))
        used={colors[w] for w in adj[v] if w in colors};colors[v]=next(k for k in range(n) if k not in used)
    return best,[colors[v] for v in range(n)]
def encode(n,edges,k,clique):
    var=lambda v,c:1+v*k+c
    clauses=[]
    for v in range(n):
        clauses.append([var(v,c) for c in range(k)])
        clauses.extend([-var(v,a),-var(v,b)] for a,b in itertools.combinations(range(k),2))
    for a,b in edges:
        for c in range(k):clauses.append([-var(a,c),-var(b,c)])
    # Valid clique fixed to distinct named colors, remaining colors first-use ordered.
    for c,v in enumerate(clique):clauses.append([var(v,c)])
    order=clique+[v for v in range(n) if v not in clique]
    for i,v in enumerate(order):
        for c in range(len(clique),k):
            clauses.append([-var(v,c)]+[var(w,c-1) for w in order[:i]])
    return clauses
def solve(task):
    name,n,edges,k,clique,seconds=task;clauses=encode(n,edges,k,clique)
    raw=('p cnf '+str(n*k)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n'for c in clauses)).encode()
    with gzip.open(HERE/(name+'.cnf.gz'),'wb')as f:f.write(raw)
    with Solver(name='g4',bootstrap_with=clauses,with_proof=True)as solver:
        timer=threading.Timer(seconds,solver.interrupt);begin=time.monotonic();timer.start()
        try:got=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join()
        rec=dict(name=name,k=k,status='SAT'if got else 'UNSAT_UNCERTIFIED'if got is False else 'UNKNOWN',seconds=time.monotonic()-begin,
                 statistics=solver.accum_stats(),cnf_sha256=hashlib.sha256(raw).hexdigest(),variables=n*k,clauses=len(clauses))
        if got:
            signed=set(solver.get_model());color=[next(c for c in range(k)if 1+v*k+c in signed)for v in range(n)]
            assert all(color[a]!=color[b]for a,b in edges);rec['coloring']=color
            rec['coloring_sha256']=hashlib.sha256(json.dumps(color).encode()).hexdigest()
        elif got is False:
            (HERE/(name+'.drup')).write_text('\n'.join(solver.get_proof())+'\n');rec['proof_sha256']=sha(HERE/(name+'.drup'))
    (HERE/(name+'.json')).write_text(json.dumps(rec,indent=2)+'\n');print(name,rec['status'],round(rec['seconds'],3),rec['statistics'],flush=True);return rec
def calibrate():
    rng=random.Random(799000);records=[]
    for j in range(48):
        n=2+j%5;edges=[e for e in itertools.combinations(range(n),2)if rng.randrange(2)];clique,_=bounds(n,edges)
        for k in range(len(clique),min(n,len(clique)+2)+1):
            expected=any(all(cs[a]!=cs[b]for a,b in edges)for cs in itertools.product(range(k),repeat=n))
            with Solver(name='g4',bootstrap_with=encode(n,edges,k,clique))as solver:got=solver.solve()
            assert got==expected;records.append(dict(n=n,edges=edges,k=k,expected=expected))
    for k in (3,4,5):
        n=3*k;edges=[(a,b)for a,b in itertools.combinations(range(n),2)if a%k!=b%k];clique=list(range(k))
        with Solver(name='g4',bootstrap_with=encode(n,edges,k,clique))as solver:assert solver.solve()
    return records
def main():
    calibration=calibrate();(HERE/'calibration.json').write_text(json.dumps(calibration,indent=2)+'\n')
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes());inputs={};tasks=[]
    for name,skip in [('full',0),('body',1)]:
        edges,occ=graph(rows,skip);clique,color=bounds(83,edges)
        matches=[graph(c['full'],skip)[0]==edges for c in controls[:2]];assert all(matches)
        inputs[name]=dict(skip=skip,edges=edges,occurrences=[dict(edge=e,cells=occ[e])for e in edges],clique=clique,greedy_coloring=color,control_graph_matches=matches)
        print(name,'edges',len(edges),'clique',len(clique),'upper',max(color)+1,flush=True)
        tasks.extend((f'{name}_{k}',83,edges,k,clique,20)for k in range(len(clique),max(color)+2))
    (HERE/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
    with ProcessPoolExecutor(max_workers=16)as pool:records=list(pool.map(solve,tasks))
    paths=[ROOT/'data/corpus.json',ROOT/'experiments/short_lag_resync_audit/controls.json',HERE/'PLAN.md',HERE/'run.py',HERE/'calibration.json',HERE/'inputs.json']
    result=dict(records=records,max_workers=16,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in paths})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',flush=True)
if __name__=='__main__':main()
