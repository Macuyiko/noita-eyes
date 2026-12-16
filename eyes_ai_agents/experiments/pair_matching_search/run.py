import argparse
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import threading
import time
import numpy as np
import numba
import native as N

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,data):(HERE/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def arrays(direct):
    triples=[(j,x,y) for j,m in enumerate(direct) for x,y in m.items()]
    return tuple(np.array([r[i] for r in triples],np.int64) for i in (1,2,0))

def partitions(direct,total,extra):
    graph=[set() for _ in range(total)]
    for m in direct:
        for x,y in m.items():graph[x].add(y);graph[y].add(x)
    remaining=set(range(total));components=[]
    while remaining:
        component={min(remaining)};todo=list(component)
        while todo:
            for x in graph[todo.pop()]-component:component.add(x);todo.append(x)
        remaining-=component;components.append(sorted(component))
    small=[c for c in components if len(c)<=extra];out=[]
    def visit(at,chosen):
        if len(chosen)==extra:out.append(sorted(chosen));return
        if at==len(small):return
        visit(at+1,chosen)
        if len(chosen)+len(small[at])<=extra:visit(at+1,chosen+small[at])
    visit(0,[]);out.sort();assert out
    return np.array(out,np.int64).reshape(len(out),extra),components

def replay(direct,n,positions,permutations):
    pairs=list(itertools.combinations(range(n),2));active=[v for v in positions if v>=0]
    assert sorted(active)==list(range(len(pairs)))
    for op,p in zip(direct,permutations):
        assert sorted(p)==list(range(n))
        for x,y in op.items():
            assert (positions[x]<0)==(positions[y]<0)
            if positions[x]>=0:assert tuple(sorted(p[v] for v in pairs[positions[x]]))==pairs[positions[y]]

def plant(seed,sizes):
    rng=random.Random(seed);n=13;pairs=list(itertools.combinations(range(n),2));index={p:i for i,p in enumerate(pairs)}
    labels=rng.sample(range(83),83);positions=[-1]*83
    for i,label in enumerate(labels[:78]):positions[label]=i
    full=[];permutations=[];auxperms=[]
    for j in range(4):
        p=list(range(n));a=list(range(5))
        if j<3:rng.shuffle(p);rng.shuffle(a)
        else:
            cycle=rng.sample(range(n),3)
            for u,v in zip(cycle,cycle[1:]+cycle[:1]):p[u]=v
        permutations.append(p);auxperms.append(a)
        m={labels[i]:labels[index[tuple(sorted(p[v] for v in pair))]] for i,pair in enumerate(pairs)}
        m.update({labels[78+i]:labels[78+a[i]] for i in range(5)});full.append(m)
    direct=[{x:full[j][x] for x in rng.sample(range(83),size)} for j,size in enumerate(sizes)]
    fixedpairs=[x for x in labels[:78] if full[3][x]==x]
    fixed=rng.sample(fixedpairs,8)+rng.sample(labels[78:],2)
    outside=next(v for v in rng.sample(range(n),n) if v not in cycle)
    start=labels[index[tuple(sorted((cycle[0],outside)))]];middle=full[3][start];end=full[3][middle]
    chain={start,middle,end}
    other=next(x for x in rng.sample(labels[:78],78) if full[3][x]!=x and x not in chain and full[3][x] not in chain)
    direct.append({**{x:x for x in fixed},start:middle,middle:end,other:full[3][other]})
    replay(direct,n,positions,permutations)
    return dict(seed=seed,direct=direct,full=full,positions=positions,permutations=permutations,auxiliary_permutations=auxperms,
                direct_sha256=digest(direct),chart_sha256=digest(positions),stutter_cycle=cycle)

def tiny_fixtures():
    rng=random.Random(682999);out=[];pairs=list(itertools.combinations(range(4),2));idx={p:i for i,p in enumerate(pairs)}
    for k in range(8):
        labels=rng.sample(range(6),6);truth=[-1]*6
        for i,x in enumerate(labels):truth[x]=i
        direct=[]
        for j in range(4):
            perm=rng.sample(range(4),4)
            full={labels[i]:labels[idx[tuple(sorted(perm[v] for v in pair))]] for i,pair in enumerate(pairs)}
            direct.append({x:full[x] for x in rng.sample(range(6),4)})
        if k>=4:
            direct[0]=dict(enumerate(range(6)));a,b=rng.sample(range(6),2);direct[0][a]=b;direct[0][b]=a
        src,dst,ops=arrays(direct);costs=[]
        for chart in itertools.permutations(range(6)):costs.append(int(N.objective(np.array(chart,np.int64),src,dst,ops,4)[0]))
        assert (min(costs)==0)==(k<4)
        out.append(dict(direct=direct,costs=costs,minimum=min(costs),positive=k<4))
    return out

def preflight():
    tiny=tiny_fixtures();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    direct=actual_maps(rows);source=plant(682000,[len(m) for m in direct[:3]])
    sm=[{int(k):v for k,v in m.items()} for m in source['direct']];src,dst,ops=arrays(sm)
    pos=np.array(source['positions'],np.int64);error,perms=N.objective(pos,src,dst,ops,13);assert error==0
    replay(sm,13,pos.tolist(),perms.tolist());aux,components=partitions(sm,83,5)
    rng=random.Random(682001);left,right=N.pair_endpoints(13);weight,base=N.weights(pos,src,dst,ops,13)
    checks=[];labels=[i for i,v in enumerate(pos) if v>=0]
    for k in range(256):
        a,b=rng.sample(labels,2);before=pos.copy();original=weight.copy()
        N.swap_update(pos,a,b,src,dst,ops,weight,left,right)
        rebuilt,bb=N.weights(pos,src,dst,ops,13);assert np.array_equal(weight,rebuilt) and bb==base
        score=sum(int(N.matching(weight[j])[0]) for j in range(4));assert base-score==N.objective(pos,src,dst,ops,13)[0]
        checks.append([a,b,base-score])
        if k%2==0:
            N.swap_update(pos,a,b,src,dst,ops,weight,left,right);assert np.array_equal(pos,before) and np.array_equal(weight,original)
    # Compile heuristic before its timed phases; truth is supplied only to this diagnostic.
    N.anneal(src,dst,ops,aux,13,83,1,np.uint64(682),1.0,np.array(source['positions'],np.int64),True)
    save('preflight.json',dict(status='PASS',tiny=tiny,incremental_checks=checks,known_chart_error=int(error),
                              components=components,auxiliary_sets=len(aux),numpy=np.__version__,numba=numba.__version__))
    save('source.json',source);print(json.dumps(dict(preflight='PASS',tiny_charts=5760,incremental=256,source_known_error=int(error),auxiliary_sets=len(aux))),flush=True)

def actual_maps(rows):
    direct=[]
    for a,s,b,t,length in WINDOWS:
        pairs=list(zip(rows[a][s+1:s+length],rows[b][t+1:t+length]));m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(m)==len(set(m.values()));direct.append(m)
    return direct

def fit(direct,name,budget=600):
    src,dst,ops=arrays(direct);aux,components=partitions(direct,83,5)
    # Native signature already compiled by preflight; no source chart supplied here.
    deadline=time.monotonic()+budget;start=time.monotonic();stop=threading.Event()
    lock=threading.Lock();global_best=[10**9];progress=[];totals=[0,0,0];worker_seeds=[]
    def worker(worker_id):
        state=np.uint64(68200000+worker_id+1);worker_seeds.append(int(state))
        best=10**9;bestpos=np.full(83,-1,np.int64);batch=0;proposals=0;accepted=0;guided=0;fresh=0
        while time.monotonic()<deadline and not stop.is_set():
            reuse=batch%4!=0 and best<10**9
            if not reuse:fresh+=1
            temp=(.5,1.,2.,4.)[(batch+worker_id)%4]
            error,pos,state,done,yes,goal=N.anneal(src,dst,ops,aux,13,83,25000,state,temp,bestpos,reuse)
            state=np.uint64(state);batch+=1;proposals+=int(done);accepted+=int(yes);guided+=int(goal)
            if error<best:best=int(error);bestpos=pos.copy()
            with lock:
                totals[0]+=int(done);totals[1]+=1;totals[2]+=int(not reuse)
                if error<global_best[0]:
                    global_best[0]=int(error);progress.append(dict(seconds=time.monotonic()-start,error=int(error),worker=worker_id,proposals=totals[0]))
                    print(json.dumps(dict(phase=name,**progress[-1])),flush=True)
            if error==0:stop.set();break
        return dict(worker=worker_id,seed=68200000+worker_id+1,batches=batch,proposals=proposals,fresh_restarts=fresh,
                    accepted=accepted,guided=guided,error=best,positions=bestpos.tolist())
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures=[pool.submit(worker,j) for j in range(16)];remaining=set(futures)
        while remaining:
            done,remaining=wait(remaining,timeout=20,return_when=FIRST_COMPLETED)
            if not done:print(json.dumps(dict(phase=name,pending=len(remaining),seconds=time.monotonic()-start,best_error=global_best[0],proposals=totals[0],batches=totals[1])),flush=True)
        results=[f.result() for f in futures]
    winner=min(results,key=lambda r:(r['error'],r['worker']));positions=np.array(winner['positions'],np.int64)
    error,permutations=N.objective(positions,src,dst,ops,13);assert error==winner['error']
    if error==0:replay(direct,13,positions.tolist(),permutations.tolist())
    result=dict(status='WITNESS' if error==0 else 'UNKNOWN',error=int(error),positions=positions.tolist(),permutations=permutations.tolist(),
                seconds=time.monotonic()-start,budget=budget,workers=16,proposals_per_batch=25000,temperatures=[.5,1.,2.,4.],
                final_temperature=.05,guide_percent=70,source_truth_supplied=False,base_seed=68200000,
                auxiliary_sets=len(aux),component_sizes=sorted(map(len,components),reverse=True),direct_sha256=digest(direct),
                chart_sha256=digest(positions.tolist()),workers_result=results,progress=progress,
                total_proposals=sum(r['proposals'] for r in results),total_batches=sum(r['batches'] for r in results),fresh_restarts=sum(r['fresh_restarts'] for r in results))
    save(name+'_fit.json',result);print(json.dumps(dict(phase=name,status=result['status'],error=result['error'],seconds=result['seconds'],proposals=result['total_proposals'])),flush=True)
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['preflight','search']);args=parser.parse_args()
    if args.phase=='preflight':preflight();return
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    source=json.loads((HERE/'source.json').read_bytes());direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
    # Compile with a fresh chart, never source truth, outside timed phase.
    src,dst,ops=arrays(direct);aux,_=partitions(direct,83,5)
    N.anneal(src,dst,ops,aux,13,83,1,np.uint64(682),1.,np.full(83,-1,np.int64),False)
    blind=fit(direct,'source');gate=blind['status']=='WITNESS';target=None
    if gate:
        rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
        target=fit(actual_maps(rows),'target')
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'native.py',HERE/'run.py',HERE/'preflight.json',HERE/'source.json',HERE/'source_fit.json']
    if target is not None:files.append(HERE/'target_fit.json')
    save('result.json',dict(source_gate=gate,target_admitted=target is not None,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}))

if __name__=='__main__':main()
