import itertools,json,subprocess
from run import HERE,body
from ortools.sat.python import cp_model

def unpack(x,seed):
    a,b=seed['raw']
    word,chart,deck=(seed[k] for k in ['word','recipe','deck'])
    parts=[]
    for u in set(word):
        slots={2*u+1,2*u+2,chart[u]}
        overlap=[p for p in parts if p & slots]
        parts=[p for p in parts if not p & slots]+[set.union(slots,*overlap)]
    out=[]
    for slots in parts:
        actors=sorted(u for u in set(word) if 2*u+1 in slots)
        rename={s:q for j,u in enumerate(actors) for s,q in [(2*u+1,2*j+1),(2*u+2,2*j+2)]}
        root,=slots-rename.keys()
        rename[root]=0
        subset={a+i:actors.index(u) for i,u in enumerate(word) if u in actors}
        labels={x[i] for i in subset}
        local_deck=[-1]*len(slots)
        for s,q in rename.items():
            if deck[s] in labels:local_deck[q]=deck[s]
        out.append(([rename[chart[u]] for u in actors],local_deck,subset,labels))
    return out

def extend(x,seed,a,tag):
    start,b=seed['raw']
    parts=unpack(x,seed)
    fresh=sorted(set(x[a:start])-set(x[start:b]))
    print(tag,'seeds',len(parts),'new labels',len(fresh),flush=True)
    trial=[];names=[]
    parts=parts+[([0],[-1]*3,{},set())]
    for j,(chart,deck,word,labels) in enumerate(parts):
        for n in range(min(4,len(fresh))+1):
            for extra in itertools.combinations(fresh,n):
                if not word and not extra:continue
                allowed=labels|set(extra)
                before=[(i,x[i]) for i in reversed(range(a,start)) if x[i] in allowed]
                if any(c[1]==d[1] for c,d in zip(before,before[1:])):continue
                k=len(chart)
                fields=[len(names),len(before),k,min(12,k+len(before)),70000]+chart+deck+[v for pair in before for v in pair]
                names.append((j,extra))
                trial.append(' '.join(map(str,fields)))
    source=HERE/(tag+'_input')
    source.write_text('\n'.join(trial)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/'+source.name+' job && ls job* | xargs -P12 -I@ sh -c "/case/warm < @ > out@" && cat outjob*']
    output=subprocess.run(cmd,text=True,capture_output=True,check=True)
    assert len(output.stdout.splitlines())==len(trial)
    fits=[]
    for line in output.stdout.splitlines():
        idx,nodes,k,*nums=map(int,line.split())
        if not k:continue
        j,extra=names[idx]
        word=parts[j][2]|{i:u for i,u in enumerate(nums[k:]) if u>=0}
        fits.append((j,extra,nums[:k],word))
    model=cp_model.CpModel()
    uses=[model.new_bool_var(str(i)) for i in range(len(fits))]
    for j in range(len(parts)-1):
        model.add(sum(u for u,f in zip(uses,fits) if f[0]==j)==1)
    for c in fresh:model.add(sum(u for u,f in zip(uses,fits) if c in f[1])==1)
    cost=sum((2*len(f[2])+1)*u for u,f in zip(uses,fits))
    model.add(cost<=83);model.minimize(cost)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=15
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(tag+'.log')).open('w') as log:
        solver.log_callback=log.write
        status=solver.solve(model)
    record=dict(raw=[a,b],status=solver.status_name(status),counts=[sum(f[0]==j for f in fits) for j in range(len(parts))])
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        chosen=[f for u,f in zip(uses,fits) if solver.value(u)]
        count=sum(len(f[2]) for f in chosen)
        offset=0;recipe=[0]*41;mapping={}
        for idx,(_,_,chart,local_word) in enumerate(chosen):
            for u,z in enumerate(chart):recipe[offset+u]=2*offset+z if z else (2*count+idx if idx else 0)
            mapping.update({i:offset+u for i,u in local_word.items()})
            offset+=len(chart)
        word=[mapping[i] for i in range(a,b)]
        cards=body.physical(recipe,word,list(range(83)))
        labels=dict(zip(cards,x[a:b]))
        assert len(labels)==len(set(x[a:b]))
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(x[a:b])),strict=True))
        deck=[labels[i] for i in range(83)]
        assert body.physical(recipe,word,deck)==x[a:b]
        record.update(recipe=recipe,word=word,deck=deck)
    print(tag,record['status'],record['counts'],flush=True)
    (HERE/(tag+'.json')).write_text(json.dumps(record,indent=2))
    return record

if __name__=='__main__':
    x=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']['E2']
    seed=json.loads((HERE/'pool_26_118.json').read_bytes())
    for a in [3,15,22]:
        extend(x,seed,a,'warm_%d'%a)
