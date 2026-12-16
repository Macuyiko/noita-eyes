from pathlib import Path
import itertools,json,random,subprocess,sys

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'three_slot_incremental_assembly'
sys.path.insert(0,str(PREV))
from warm import unpack,body
from ortools.sat.python import cp_model

def execute(rows):
    source=HERE/'requests.txt'
    source.write_text('\n'.join(rows)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/requests.txt job && ls job* | xargs -P12 -I@ sh -c "/case/join < @ > out@" && cat outjob*']
    result=subprocess.run(cmd,text=True,capture_output=True,check=True)
    lines=[list(map(int,s.split())) for s in result.stdout.splitlines()]
    assert len(lines)==len(rows)
    return lines

def request(j,chart,seq,cut,cap):
    return ' '.join(map(str,[j,len(seq),len(chart),cap,cut,*chart,*[v for pair in seq for v in pair]]))

def charts(base):
    yield tuple(base)
    k=len(base)
    for z in range(2*k+1):
        yield (*base,z)
    # Insert a parent between any selected subset of siblings and its old boundary.
    for z in set(base):
        children=[u for u,t in enumerate(base) if t==z]
        for n in range(1,len(children)+1):
            for part in itertools.combinations(children,n):
                for h in [2*k+1,2*k+2]:
                    q=list(base)
                    for u in part:q[u]=h
                    yield (*q,z)

def controls():
    rng=random.Random(1000)
    rows=[];cases=[]
    for i in range(120):
        k=rng.randrange(1,6); chart=[rng.randrange(2*u+1) for u in range(k)]
        w=rng.choices(range(k),k=9);w+=w[:5]
        output=body.physical(chart,w,list(range(83)))
        seq=list(zip(list(range(9))+list(range(5)),output))
        rows.append(request(i,chart,seq,rng.randrange(len(w)+1),200000))
        cases.append((chart,seq))
    rows.append(request(120,[0,1],[(0,17),(1,17)],1,10000))
    for j,calls,ok,*w in execute(rows):
        if j==120:
            assert not ok;continue
        assert ok and w[:5]==w[9:]
        chart,seq=cases[j];ct=[v for _,v in seq]
        replay=body.physical(chart,w,list(range(83)))
        assert len(set(zip(replay,ct)))==len(set(ct))==len(set(replay))

def fit(x,seedname,start,tag):
    seed=json.loads((PREV/(seedname+'.json')).read_bytes())
    a,b=seed['raw']
    parts=unpack(x,seed)+[([0],[],{},set())]
    fresh=sorted(set(x[start:a])-set(x[a:b]))
    cases=[]
    for j,(base,deck,oldword,labels) in enumerate(parts):
        for n in range(len(fresh)+1):
            for extra in itertools.combinations(fresh,n):
                if not labels and not extra:continue
                idx=[i for i in range(start,b) if x[i] in labels|set(extra)]
                if any(x[p]==x[q] for p,q in zip(idx,idx[1:])):continue
                seq=[(i-35 if 76<=i<106 else i,x[i]) for i in idx]
                cases.append((j,extra,base,idx,seq))
    fits={}
    seen=set()
    for stage in range(3):
        requests=[];jobs=[]
        for c,(j,extra,base,idx,seq) in enumerate(cases):
            if c in fits:continue
            configs=list(dict.fromkeys(charts(base))) if stage else [tuple(base)]
            for chart in configs:
                if 2*len(chart)+1<len(set(x[i] for i in idx)):continue
                for cut in ([len(seq)//2] if stage<2 else [0,len(seq),sum(i<41 for i in idx),sum(i<76 for i in idx)]):
                    key=c,chart,cut
                    if key in seen:continue
                    seen.add(key)
                    requests.append(request(len(jobs),chart,seq,cut,12000))
                    jobs.append((c,chart))
        if requests:
            for job,_,ok,*w in execute(requests):
                if not ok:continue
                c,chart=jobs[job];j,extra,_,idx,_=cases[c]
                if c in fits and len(fits[c][2])<=len(chart):continue
                fits[c]=(j,extra,chart,dict(zip(idx,w)))
        print(tag,stage,len(jobs),[sum(f[0]==j for f in fits.values()) for j in range(len(parts))],flush=True)
        model=cp_model.CpModel();use={c:model.new_bool_var(str(c)) for c in fits}
        for j in range(len(parts)-1):model.add(sum(use[c] for c,f in fits.items() if f[0]==j)==1)
        for v in fresh:model.add(sum(use[c] for c,f in fits.items() if v in f[1])==1)
        cost=sum((2*len(f[2])+1)*use[c] for c,f in fits.items())
        model.add(cost<=83);model.minimize(cost)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=10
        solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
        with (HERE/(tag+'.log')).open('a') as log:
            solver.log_callback=log.write
            status=solver.solve(model)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):continue
        chosen=[f for c,f in fits.items() if solver.value(use[c])]
        count=sum(len(f[2]) for f in chosen);off=0;recipe=[0]*41;mapping={}
        for j,(_,_,chart,word) in enumerate(chosen):
            for u,z in enumerate(chart):recipe[off+u]=2*off+z if z else (2*count+j if j else 0)
            mapping.update({i:off+u for i,u in word.items()});off+=len(chart)
        word=[mapping[i] for i in range(start,b)]
        cards=body.physical(recipe,word,list(range(83)))
        labels=dict(zip(cards,x[start:b]))
        assert len(labels)==len(set(x[start:b]))
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(x[start:b])),strict=True))
        deck=[labels[i] for i in range(83)]
        assert body.physical(recipe,word,deck)==x[start:b]
        result=dict(raw=[start,b],recipe=recipe,word=word,deck=deck,source=seedname)
        (HERE/(tag+'.json')).write_text(json.dumps(result,indent=2))
        print('physical replay',tag,start,b,flush=True)
        return result
    (HERE/(tag+'.json')).write_text(json.dumps(dict(raw=[start,b],source=seedname,status='no constructed cover')))
if __name__=='__main__':
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,x.values()))==1036
    controls()
    for seed in ['warm_22','rev_22','pool_26_118']:
        if fit(x['E2'],seed,3,'full_'+seed):break
