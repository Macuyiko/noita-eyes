import argparse
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys
import threading
import time
import numpy as np
import numba
import construct as G
import moves as M

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
OLD=ROOT/'experiments/pair_matching_search'
sys.path.insert(0,str(OLD));spec=importlib.util.spec_from_file_location('frozen_n682',OLD/'run.py')
X=importlib.util.module_from_spec(spec);spec.loader.exec_module(X);sys.path.pop(0)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,data):(HERE/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
def arrays(direct):return X.arrays(direct)
def st_arrays(stutter):return np.array(list(stutter),np.int64),np.array(list(stutter.values()),np.int64)
def mask(total,fixed,chain,path):
    out=np.zeros(total,np.bool_);out[fixed+chain+path]=True;return out

def tiny():
    pairs=list(itertools.combinations(range(4),2));idx={p:i for i,p in enumerate(pairs)};types=G.templates(4);out=[]
    for r in (0,1):
        stutter={0:1,1:2,3:4}
        if r:stutter[5]=5
        fixed,chain,path=G.shape(stutter);brute=set();generated=set();charts=0
        for positions in itertools.permutations(range(6)):
            found=False
            for p in itertools.permutations(range(4)):
                if all(tuple(sorted(p[v] for v in pairs[positions[a]]))==pairs[positions[b]] for a,b in stutter.items()):found=True;break
            if found:brute.add(G.canonical_chart(positions,4));charts+=1
        for template in types:
            if not G.eligible(template,r):continue
            q=template['slots']
            for injection in itertools.permutations(template['fixed'],r):
                for s,t in template['frames']:
                    positions=[-1]*6
                    for a,b in zip(fixed,injection):positions[a]=b
                    for a,b in zip(chain+path,[s,q[s],q[q[s]],t,q[t]]):positions[a]=b
                    free=[i for i,v in enumerate(positions) if v<0];unused=sorted(set(range(6))-set(positions))
                    for rest in itertools.permutations(unused):
                        chart=positions[:]
                        for a,b in zip(free,rest):chart[a]=b
                        assert G.valid(chart,stutter,q);generated.add(G.canonical_chart(chart,4))
        assert generated==brute and bool(brute)==(r==0)
        out.append(dict(fixed_count=r,stutter=stutter,exhaustive_charts=720,valid_charts=charts,canonical_classes=[list(c) for c in sorted(brute)]))
    return out

def preflight():
    small=tiny();types=G.templates(13);assert len(types)==101
    rng=random.Random(684999);checks=[];type_counts={};attempt=0
    for r in (7,8,9,10):
        fixed=list(range(r))+list(range(78,78+10-r));chain=[r,r+1,r+2];path=[r+3,r+4]
        stutter={**{x:x for x in fixed},chain[0]:chain[1],chain[1]:chain[2],path[0]:path[1]}
        direct=[]
        for size in (26,29,27):
            perm=rng.sample(range(78),78);perm+=list(range(78,83))
            direct.append({x:perm[x] for x in rng.sample(range(83),size)})
        src,dst,ops=arrays(direct);ss,tt=st_arrays(stutter);constrained=mask(83,fixed,chain,path)
        selected=[i for i,t in enumerate(types) if G.eligible(t,r)];type_counts[str(r)]=len(selected)
        for index in selected:
            template=types[index];q=np.array(template['slots'],np.int64)
            pos=np.array(G.chart(rng,template,list(range(78,83)),83,fixed,chain,path),np.int64)
            state=np.uint64(684000+index+r*100)
            for mode in [0,75,91,96]*8:
                value,perms=M.energy(pos,src,dst,ops,13)
                new,state,kind=M.proposal(pos,q,np.array(chain,np.int64),np.array(path,np.int64),constrained,ss,tt,src,dst,ops,perms,state,mode,13)
                state=np.uint64(state)
                assert G.valid(new.tolist(),stutter,template['slots'])
                assert sorted(x for x in new if x>=0)==list(range(78))
                record=dict(r=r,type=index,before=pos.tolist(),after=new.tolist(),mode=mode,kind=int(kind),stutter=stutter)
                if attempt%127==0:
                    record.update(primary_maps=direct,error=int(M.energy(new,src,dst,ops,13)[0]))
                checks.append(record);pos=new;attempt+=1
            # Compile and exercise acceptance/update logic on nonzero primary scores.
            error,best,*_=M.anneal(src,dst,ops,ss,tt,q,np.array(chain,np.int64),np.array(path,np.int64),constrained,pos,50,state,1.,13)
            assert G.valid(best.tolist(),stutter,template['slots'])
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=X.actual_maps(rows);source=X.plant(684000,[len(m) for m in actual[:3]])
    direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
    normalized,typ=G.normalize(source['positions'],source['permutations'][3],13)
    index=next(i for i,t in enumerate(types) if t['type']==typ);template=types[index]
    assert G.valid(normalized,direct[3],template['slots'])
    src,dst,ops=arrays(direct[:3]);assert M.energy(np.array(normalized,np.int64),src,dst,ops,13)[0]==0
    fixed,chain,path=G.shape(direct[3]);aux,components=X.partitions(direct,83,5)
    for a in aux:
        assert not set(a)&set(chain+path)
        assert all(direct[3][x]==x for x in direct[3] if x in set(a))
    assert [normalized[chain[0]],normalized[path[0]]] in template['frames']
    save('templates.json',types);save('source.json',source)
    save('preflight.json',dict(status='PASS',tiny=small,move_checks=checks,type_counts=type_counts,normalized_source_chart=normalized,
                              normalized_source_type=index,known_source_error=0,source_auxiliary_sets=len(aux),source_components=components,
                              numpy=np.__version__,numba=numba.__version__))
    print(json.dumps(dict(preflight='PASS',tiny_charts=1440,move_transitions=len(checks),type_counts=type_counts,source_auxiliary_sets=len(aux))),flush=True)

def fit(direct,types,name,budget=600):
    fixed,chain,path=G.shape(direct[3]);src,dst,ops=arrays(direct[:3]);ss,tt=st_arrays(direct[3]);constrained=mask(83,fixed,chain,path)
    aux,components=X.partitions(direct,83,5)
    counts=sorted({len(set(fixed)-set(a)) for a in aux})
    eligible={r:[i for i,t in enumerate(types) if G.eligible(t,r)] for r in counts}
    for a in aux:
        assert not set(a)&set(chain+path) and all(x==y for x,y in direct[3].items() if x in set(a))
        assert len(set(fixed)-set(a)) in eligible
    start=time.monotonic();deadline=start+budget;stop=threading.Event();lock=threading.Lock();global_best=[10**9];totals=[0,0];progress=[]
    def worker(j):
        rng=random.Random(68410001+j);state=np.uint64(68400001+j);best=10**9;bestpos=np.full(83,-1,np.int64);besttype=-1
        batches=proposals=accepted=fresh=0;kinds=np.zeros(5,np.int64);trials={}
        while time.monotonic()<deadline and not stop.is_set():
            reuse=batches%4!=0 and besttype>=0
            if reuse:initial=bestpos;index=besttype
            else:
                a=aux[rng.randrange(len(aux))].tolist();r=len(set(fixed)-set(a));index=rng.choice(eligible[r])
                initial=np.array(G.chart(rng,types[index],a,83,fixed,chain,path),np.int64);fresh+=1
            q=np.array(types[index]['slots'],np.int64);trials[str(index)]=trials.get(str(index),0)+1
            error,pos,state,done,yes,counts=M.anneal(src,dst,ops,ss,tt,q,np.array(chain,np.int64),np.array(path,np.int64),constrained,initial,25000,state,(.5,1.,2.,4.)[(batches+j)%4],13)
            state=np.uint64(state);batches+=1;proposals+=int(done);accepted+=int(yes);kinds+=counts
            if error<best:best=int(error);bestpos=pos.copy();besttype=index
            with lock:
                totals[0]+=int(done);totals[1]+=1
                if error<global_best[0]:
                    global_best[0]=int(error);row=dict(seconds=time.monotonic()-start,error=int(error),worker=j,proposals=totals[0],type=types[index]['type'])
                    progress.append(row);print(json.dumps(dict(phase=name,**row)),flush=True)
            if error==0:stop.set();break
        return dict(worker=j,seed=68400001+j,restart_seed=68410001+j,batches=batches,proposals=proposals,accepted=accepted,fresh_restarts=fresh,
                    kinds=kinds.tolist(),type_trials=trials,error=best,positions=bestpos.tolist(),type=besttype)
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures=[pool.submit(worker,j) for j in range(16)];pending=set(futures)
        while pending:
            done,pending=wait(pending,timeout=20,return_when=FIRST_COMPLETED)
            if not done:print(json.dumps(dict(phase=name,pending=len(pending),seconds=time.monotonic()-start,best_error=global_best[0],proposals=totals[0])),flush=True)
        workers=[f.result() for f in futures]
    winner=min(workers,key=lambda w:(w['error'],w['worker']));positions=np.array(winner['positions'],np.int64);template=types[winner['type']]
    error,primary=M.energy(positions,src,dst,ops,13);assert error==winner['error']
    assert G.valid(positions.tolist(),direct[3],template['slots'])
    permutations=primary.tolist()+[template['permutation']]
    if error==0:X.replay(direct,13,positions.tolist(),permutations)
    result=dict(status='WITNESS' if error==0 else 'UNKNOWN',error=int(error),positions=positions.tolist(),permutations=permutations,type=winner['type'],
                seconds=time.monotonic()-start,budget=budget,workers=16,source_truth_supplied=False,proposals_per_batch=25000,
                temperatures=[.5,1.,2.,4.],final_temperature=.05,proposal_percentages=[70,20,5,5],max_move_attempts=16,
                auxiliary_sets=len(aux),component_sizes=sorted(map(len,components),reverse=True),eligible_type_counts={str(r):len(v) for r,v in eligible.items()},
                direct_sha256=digest(direct),chart_sha256=digest(positions.tolist()),workers_result=workers,progress=progress,
                total_proposals=sum(w['proposals'] for w in workers),total_batches=sum(w['batches'] for w in workers),fresh_restarts=sum(w['fresh_restarts'] for w in workers))
    save(name+'_fit.json',result);print(json.dumps(dict(phase=name,status=result['status'],error=result['error'],seconds=result['seconds'],proposals=result['total_proposals'])),flush=True);return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['preflight','search']);args=parser.parse_args()
    if args.phase=='preflight':preflight();return
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS';types=json.loads((HERE/'templates.json').read_bytes())
    source=json.loads((HERE/'source.json').read_bytes());direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
    # Compile without the known chart, before timing the blind phase.
    fixed,chain,path=G.shape(direct[3]);aux,_=X.partitions(direct,83,5);a=aux[0].tolist();r=len(set(fixed)-set(a));index=next(i for i,t in enumerate(types) if G.eligible(t,r))
    pos=np.array(G.chart(random.Random(684),types[index],a,83,fixed,chain,path),np.int64)
    src,dst,ops=arrays(direct[:3]);ss,tt=st_arrays(direct[3])
    M.anneal(src,dst,ops,ss,tt,np.array(types[index]['slots'],np.int64),np.array(chain,np.int64),np.array(path,np.int64),mask(83,fixed,chain,path),pos,1,np.uint64(684),1.,13)
    blind=fit(direct,types,'source');gate=blind['status']=='WITNESS';target=None
    if gate:
        rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
        target=fit(X.actual_maps(rows),types,'target')
    files=[ROOT/'data/corpus.json',Path(X.__file__),Path(M.C.__file__)]+[HERE/name for name in ['PLAN.md','construct.py','moves.py','run.py','templates.json','preflight.json','source.json','source_fit.json']]
    if target is not None:files.append(HERE/'target_fit.json')
    save('result.json',dict(source_gate=gate,target_admitted=target is not None,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}))

if __name__=='__main__':main()
