import itertools
import json
import subprocess
from ortools.sat.python import cp_model
from local import HERE,ROOT

def physical(recipe,word,deck):
    deck=deck.copy()
    output=[]
    for u in word:
        head,tail,attachment=2*u+1,2*u+2,recipe[u]
        output.append(deck[head])
        before=deck.copy()
        for a,b in ((head,tail),(tail,attachment),(attachment,head)):
            deck[b]=before[a]
    return output

def search(text,a,b,tag,max_groups=3):
    trace=text[a:b]
    ids=[i-35 if 76<=i<106 else i for i in range(a,b)]
    parts=[{v} for v in sorted(set(ids))]
    for c in sorted(set(trace)):
        group={v for v,label in zip(ids,trace) if label==c}
        collect=[g for g in parts if g & group]
        parts=[g for g in parts if not g & group]+[set.union(*collect)]
    groups=sorted(tuple(sorted(g)) for g in parts)
    clusters=[]
    lines=[]
    for n in range(1,max_groups+1):
        for part in itertools.combinations(range(len(groups)),n):
            which=set().union(*(groups[i] for i in part))
            stream=[(i,c) for i,c in zip(ids,trace) if i in which]
            if any(r[1]==s[1] for r,s in zip(stream,stream[1:])):continue
            lines.append(' '.join(map(str,[len(clusters),len(stream),min(5,len(which)),300000]+[v for pair in stream for v in pair])))
            clusters.append(part)
    native=subprocess.run(['docker','run','--rm','-i','--entrypoint','/case/body','-v',str(HERE)+':/case','eyes-kissat-proof-n859'],
                          input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    candidates=[]
    capped=0
    for line in native.stdout.splitlines():
        which,nodes,k,*rest=map(int,line.split())
        capped+=int(not k and nodes>=300000)
        if k:candidates.append((clusters[which],rest[:k],rest[k:]))
    assert len(native.stdout.splitlines())==len(lines)
    model=cp_model.CpModel()
    use=[model.new_bool_var('u'+str(i)) for i in range(len(candidates))]
    for i in range(len(groups)):
        model.add(sum(var for var,(part,_,_) in zip(use,candidates) if i in part)==1)
    cost=sum((2*len(chart)+1)*var for var,(_,chart,_) in zip(use,candidates))
    model.add(cost<=83)
    model.minimize(cost)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=15
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    with (HERE/(tag+'.log')).open('w') as log:
        solver.log_callback=log.write
        status=solver.solve(model)
    record=dict(raw=[a,b],groups=len(groups),tested=len(lines),capped=capped,charts=len(candidates),cover_status=solver.status_name(status))
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        chosen=[t for u,t in zip(use,candidates) if solver.value(u)]
        count=sum(len(c) for _,c,_ in chosen)
        chart=[0]*41
        mapping={}
        offset=0
        for idx,(_,local,word) in enumerate(chosen):
            root=0 if idx==0 else 2*count+idx
            for u,z in enumerate(local):chart[offset+u]=2*offset+z if z else root
            mapping.update({i:offset+u for i,u in enumerate(word) if u>=0})
            offset+=len(local)
        word=[mapping[i] for i in ids]
        cards=physical(chart,word,list(range(83)))
        assign=dict(zip(cards,trace))
        assert len(assign)==len(set(trace)) and all(assign[k]==v for k,v in zip(cards,trace))
        assign.update(zip(sorted(set(range(83))-assign.keys()),sorted(set(range(83))-set(trace)),strict=True))
        deck=[assign[k] for k in range(83)]
        assert physical(chart,word,deck)==trace
        record.update(recipe=chart,word=word,deck=deck,components=len(chosen))
    print(tag,{k:v for k,v in record.items() if k not in ['word','deck','recipe']},flush=True)
    (HERE/(tag+'.json')).write_text(json.dumps(record,indent=2))
    return record

if __name__=='__main__':
    x=json.loads((ROOT/'data/corpus.json').read_bytes())['full']['E2']
    for a,b in [(3,118),(39,110),(40,107)]:
        search(x,a,b,'body_%d_%d'%(a,b))

