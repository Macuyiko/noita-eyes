import itertools,json,sys,subprocess,random
from pathlib import Path
from run import HERE,PREV,body
from ortools.sat.python import cp_model

def pool(x,a,b,tag,reverse=False):
    trace=x[a:b]
    ids=[i-35 if 76<=i<106 else i for i in range(a,b)]
    parts=[{u} for u in sorted(set(ids))]
    for c in sorted(set(trace)):
        inds={i for i,y in zip(ids,trace) if y==c}
        overlap=[p for p in parts if p & inds]
        parts=[p for p in parts if not p & inds]+[set.union(*overlap)]
    groups=sorted(map(tuple,(sorted(p) for p in parts)))
    fits={}
    def run(partlist,budget,kmax):
        requests=[]
        selected=[]
        for part in partlist:
            chosen=set().union(*(groups[j] for j in part))
            seq=[(i,c) for i,c in zip(ids,trace) if i in chosen]
            if any(l[1]==r[1] for l,r in zip(seq,seq[1:])):continue
            if reverse:seq.reverse()
            requests.append(' '.join(map(str,[len(selected),len(seq),min(kmax,len(chosen)),budget]+[n for pair in seq for n in pair])))
            selected.append(part)
        if not requests:return
        source=HERE/(tag+'_input')
        source.write_text('\n'.join(requests)+'\n')
        cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
             'cd /tmp && split -n r/24 /case/'+source.name+' job && ls job* | xargs -P12 -I@ sh -c "/case/body < @ > out@" && cat outjob*']
        output=subprocess.run(cmd,text=True,capture_output=True,check=True)
        assert len(output.stdout.splitlines())==len(selected)
        for line in output.stdout.splitlines():
            j,n,k,*nums=map(int,line.split())
            if k:
                chart=nums[:k]
                if reverse:chart=[0 if z==0 else z+(1 if z%2 else -1) for z in chart]
                fits[selected[j]]=(chart,nums[k:])
    def cover():
        model=cp_model.CpModel()
        terms={p:model.new_bool_var(str(p)) for p in fits}
        gaps=[model.new_bool_var('g'+str(i)) for i in range(len(groups))]
        for i in range(len(groups)):model.add(gaps[i]+sum(t for p,t in terms.items() if i in p)==1)
        cost=sum((2*len(fits[p][0])+1)*t for p,t in terms.items())
        model.add(cost<=83)
        model.minimize(100*sum(gaps)+cost)
        solver=cp_model.CpSolver()
        solver.parameters.num_search_workers=16;solver.parameters.max_time_in_seconds=8
        solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
        with (HERE/(tag+'_pool.log')).open('a') as f:
            solver.log_callback=f.write
            status=solver.solve(model)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):raise ValueError(solver.status_name(status))
        return [i for i,g in enumerate(gaps) if solver.value(g)], [p for p,t in terms.items() if solver.value(t)]
    def emit(chosen):
        count=sum(len(fits[p][0]) for p in chosen)
        off=0;recipe=[0]*41;mapping={}
        for idx,p in enumerate(chosen):
            chart,w=fits[p]
            for u,z in enumerate(chart):recipe[off+u]=2*off+z if z else (2*count+idx if idx else 0)
            for i,u in enumerate(w):
                if u>=0:mapping[i]=off+u
            off+=len(chart)
        word=[mapping[i] for i in ids]
        labels=body.physical(recipe,word,list(range(83)))
        pairs=dict(zip(labels,trace))
        assert len(pairs)==len(set(trace))
        pairs.update(zip(sorted(set(range(83))-pairs.keys()),sorted(set(range(83))-set(trace)),strict=True))
        deck=[pairs[s] for s in range(83)]
        assert body.physical(recipe,word,deck)==trace
        return dict(recipe=recipe,deck=deck,word=word,raw=[a,b])
    run(itertools.chain.from_iterable(itertools.combinations(range(len(groups)),n) for n in [1,2,3]),300000,5)
    rng=random.Random(999);history=[];sampled=set()
    for step in range(6):
        gaps,used=cover()
        history.append(dict(missing=gaps,nfit=len(fits),required=[groups[i] for i in gaps]))
        print(tag,step,history[-1],flush=True)
        record={'history':history}
        if not gaps:record.update(emit(used))
        (HERE/(tag+'.json')).write_text(json.dumps(record,indent=2))
        if not gaps or step==5:break
        n=[4,4,5,5,6][step]
        # Give uncovered groups priority, using groups that fill gaps between equal ciphertexts.
        options=[]
        for p in itertools.combinations(range(len(groups)),n):
            if not any(g in p for g in gaps) or p in sampled:continue
            which=set().union(*(groups[j] for j in p))
            seq=[c for i,c in zip(ids,trace) if i in which]
            if any(l==r for l,r in zip(seq,seq[1:])):continue
            score=sum(l==r for l,r in zip(seq,seq[2:]))
            options.append((score+rng.random()*3,p))
        options.sort()
        selections=[p for _,p in options[:600]]
        sampled.update(selections)
        run(selections,150000,7)
    return record

if __name__=='__main__':
    rows=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']
    for a,b in [(3,118),(26,110),(39,110)]:
        pool(rows['E2'],a,b,'pool_%d_%d'%(a,b))

