import hashlib
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model
from mechanics import NAMES,WINDOWS,forward,valid,decode,source
from model import build

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')


def solve(name,rows,windows,n=13,aux=5,supplied=None,limit=180,workers=16):
    start=time.perf_counter();model,refs=build(rows,windows,n,aux,supplied)
    blob=str(model.proto).encode();build_seconds=time.perf_counter()-start
    solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=limit
    solver.parameters.num_search_workers=workers;solver.parameters.random_seed=735
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/f'{name}.log').open('w',encoding='utf-8') as log:
        solver.log_callback=lambda msg:(log.write(msg+'\n'),log.flush())
        status=solver.solve(model)
    text=(HERE/f'{name}.log').read_text();accepted=status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    out=dict(name=name,status=solver.status_name(status),build_seconds=build_seconds,
             native_seconds=solver.wall_time,num_workers=workers,limit=limit,
             variables=len(model.proto.variables),constraints=len(model.proto.constraints),
             proto_sha256=hashlib.sha256(blob).hexdigest(),input_sha256=digest(rows),
             windows_sha256=digest(windows),supplied_sha256=digest(supplied) if supplied is not None else None,
             log_sha256=sha(HERE/f'{name}.log'),branches=solver.num_branches,
             conflicts=solver.num_conflicts,search_started='Starting search at' in text,
             search_start_lines=[line for line in text.splitlines() if 'Starting search at' in line],
             response_stats=solver.response_stats())
    if accepted:
        chart=[solver.value(q) for q in refs['chart']]
        assert valid(rows,chart,windows,n,aux)
        ops=decode(rows,chart,n,aux);heads=list(itertools.combinations(range(1,n),2));npairs=n*(n-1)//2
        for p,row in enumerate(rows):
            state=list(range(n))
            for t,c in enumerate(row):
                expected=0 if chart[c]>=npairs else heads[ops[p][t]][0]*n+heads[ops[p][t]][1]
                assert solver.value(refs['codes'][p][t])==expected
                assert [solver.value(x) for x in refs['states'][p][t]]==[state.index(x) for x in range(n)]
                labels=[chart.index(s) for s in range(len(chart))]
                _,state=forward(state,ops[p][t],labels,n)
            assert [solver.value(x) for x in refs['states'][p][-1]]==[state.index(x) for x in range(n)]
        out.update(chart=chart,chart_sha256=digest(chart),inputs=ops,inputs_sha256=digest(ops))
    save(f'{name}.json',out)
    print(name,out['status'],f"{out['native_seconds']:.3f}s",'search',out['search_started'],'branches',out['branches'],flush=True)
    return out


def tiny():
    rng=random.Random(735);fixtures=[];charts=list(itertools.permutations(range(7)))
    for k in range(12):
        windows=[(0,1,1,1,2)]
        if k<6:
            labels=rng.sample(range(7),7);inputs=[[rng.randrange(4) for _ in range(6)] for _ in range(2)]
            inputs[1][1:3]=inputs[0][1:3];rows=[]
            for word in inputs:
                state=list(range(4));row=[]
                for op in word:
                    c,state=forward(state,op,labels,4);row.append(c)
                rows.append(row)
        else:rows=[[rng.randrange(7) for _ in range(6)] for _ in range(2)]
        count=sum(valid(rows,q,windows,4,1) for q in charts)
        receipt=solve(f'tiny{k:02}',rows,windows,4,1,limit=10,workers=1)
        assert receipt['status'] in ('OPTIMAL','INFEASIBLE')
        assert (receipt['status']=='OPTIMAL')==(count>0)
        fixtures.append(dict(rows=rows,windows=windows,oracle_valid_charts=count,receipt=receipt))
    return fixtures


def main():
    start=time.perf_counter();full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    rows=[full[p] for p in NAMES];assert sum(map(len,rows))==1036
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'model.py',HERE/'mechanics.py',Path(__file__)]}
    fixtures=tiny();sources=[source(735000+i,list(map(len,rows))) for i in range(2)]
    save('sources.json',sources)
    supplied=[solve(f'supplied{i}',s['rows'],WINDOWS,supplied=s['chart'],limit=60) for i,s in enumerate(sources)]
    assert all(x['status'] in ('OPTIMAL','FEASIBLE') for x in supplied)
    for x,s in zip(supplied,sources):assert x['inputs']==s['inputs']
    save('preflight.json',dict(hashes=hashes,fixtures=fixtures,supplied=supplied,sources_sha256=sha(HERE/'sources.json')))
    result=dict(hashes=hashes,phases=[],complete=False,actual_unrun=True,
                coordinates='zero-based header-inclusive half-open',symbols=1036)
    save('result.json',result)
    for i,s in enumerate(sources):
        receipt=solve(f'unknown_source{i}',s['rows'],WINDOWS)
        result['phases'].append(receipt);save('result.json',result)
        if receipt['status'] not in ('OPTIMAL','FEASIBLE'):
            result['stop']='unknown positive recovery gate failed';break
    else:
        result['phases'].append(solve('actual',rows,WINDOWS));result['actual_unrun']=False
        result['stop']='frozen phases completed'
    result.update(complete=True,seconds=time.perf_counter()-start)
    save('result.json',result)


if __name__=='__main__':main()
