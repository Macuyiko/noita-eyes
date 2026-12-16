import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def odd(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def act(p,pair):
    a,b=pair
    return (p[b],p[a]) if odd(p) else (p[a],p[b])
def canonical(part):
    out=[]
    for size in part:
        block=list(range(len(out),len(out)+size));out+=block[1:]+block[:1]
    return out
def partitions(n,low=1):
    if not n:yield []
    for a in range(low,n+1):
        for tail in partitions(n-a,a):yield [a]+tail


def mechanics():
    actions=0
    for n in (3,4):
        perms=list(itertools.permutations(range(n)))
        for p,q in itertools.product(perms,repeat=2):
            pq=[p[q[i]] for i in range(n)]
            for pair in itertools.permutations(range(n),2):assert act(p,act(q,pair))==act(pq,pair);actions+=1
    inventory=[];survivors=[]
    for part in partitions(9):
        p=canonical(part);f=part.count(1);t=part.count(2)
        fixed=sum(act(p,pair)==pair for pair in itertools.permutations(range(9),2))
        assert fixed==(2*t if odd(p) else f*(f-1))
        noninv=any(p[p[x]]!=x for x in range(9))
        if fixed>=8 and noninv:survivors.append(part)
        inventory.append(dict(part=part,odd=odd(p),fixed=fixed))
    assert survivors==[[1,1,1,1,1,1,3],[1,1,1,1,5]]
    # Explicit reversible read/update prototype on n4, including auxiliary doubles.
    codec=0
    for head in itertools.permutations(range(4)):
        for op in [('pair',i,j) for i,j in itertools.permutations(range(1,4),2)]+[('diag',i) for i in range(1,4)]+[('aux',i) for i in range(2)]:
            state=list(head);before=state[:]
            if op[0]=='pair':
                _,i,j=op;eye=(state[i],state[j]);eye=eye[::-1] if odd(state) else eye
                raw=eye[::-1] if odd(state) else eye;assert (state.index(raw[0]),state.index(raw[1]))==(i,j)
                state[0],state[i],state[j]=state[i],state[j],state[0];state[1],state[2]=state[2],state[1]
                assert odd(state)==(1-odd(before))
                state[1],state[2]=state[2],state[1];state[0],state[i],state[j]=state[j],state[0],state[i]
            elif op[0]=='diag':
                _,i=op;assert state.index(state[i])==i
                state[0],state[i]=state[i],state[0];state[1],state[2]=state[2],state[1]
                assert odd(state)==odd(before)
                state[1],state[2]=state[2],state[1];state[0],state[i]=state[i],state[0]
            assert state==before;codec+=1
    return dict(action_compositions=actions,cycle_inventory=inventory,stutter_types=survivors,prototype_inverse_steps=codec)


def replay(maps,chart,actions):
    assert len(set(map(tuple,chart.values())))==len(chart)
    for m,p in zip(maps,actions):
        assert sorted(p)==list(range(len(p)))
        for x,y in m.items():assert act(p,chart[x])==tuple(chart[y])


def fit(name,maps,labels,n,stutters,budget,workers):
    start=time.monotonic();model=cp_model.CpModel();left={};right={};codes=[]
    for c in labels:
        left[c]=model.new_int_var(0,n-1,f'l{c}');right[c]=model.new_int_var(0,n-1,f'r{c}');model.add(left[c]!=right[c])
        code=model.new_int_var(0,n*n-1,f'c{c}');model.add(code==n*left[c]+right[c]);codes.append(code)
    model.add_all_different(codes);actions=[];parities=[]
    for j in range(len(maps)):
        p=[model.new_int_var(0,n-1,f'p{j}_{i}') for i in range(n)];model.add_all_different(p);actions.append(p)
        bit=model.new_bool_var(f'odd{j}');parities.append(bit);inversions=[]
        for a,b in itertools.combinations(range(n),2):
            inv=model.new_bool_var(f'inv{j}_{a}_{b}');model.add(p[a]>p[b]).only_enforce_if(inv);model.add(p[a]<p[b]).only_enforce_if(inv.Not());inversions.append(inv)
        model.add_modulo_equality(bit,sum(inversions),2)
        if j==len(maps)-1:model.add_allowed_assignments(p,stutters)
        for c,d in maps[j].items():
            a=model.new_int_var(0,n-1,f'a{j}_{c}');b=model.new_int_var(0,n-1,f'b{j}_{c}')
            model.add_element(left[c],p,a);model.add_element(right[c],p,b)
            model.add(left[d]==a).only_enforce_if(bit.Not());model.add(right[d]==b).only_enforce_if(bit.Not())
            model.add(left[d]==b).only_enforce_if(bit);model.add(right[d]==a).only_enforce_if(bit)
    fixed=sorted(x for x,y in maps[-1].items() if x==y)
    if fixed:model.add(left[fixed[0]]<right[fixed[0]])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=workers;solver.parameters.max_time_in_seconds=max(.001,budget-(time.monotonic()-start));solver.parameters.random_seed=740
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w',encoding='utf-8') as f:
        solver.log_callback=lambda s:(f.write(s+'\n'),f.flush());status=solver.solve(model)
    log=(HERE/(name+'.log')).read_text();starts=[line for line in log.splitlines() if 'Starting search at' in line]
    out=dict(name=name,status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
             workers=workers,budget=budget,branches=solver.num_branches,conflicts=solver.num_conflicts,search_start_lines=starts,
             model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),log_sha256=sha(HERE/(name+'.log')),
             maps_sha256=digest(maps),variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        chart={c:[solver.value(left[c]),solver.value(right[c])] for c in labels};p=[[solver.value(v) for v in q] for q in actions]
        replay(maps,chart,p);assert [solver.value(x) for x in parities]==list(map(odd,p));out.update(chart=chart,actions=p,parities=list(map(odd,p)))
    save(name+'.json',out);print(name,out['status'],round(out['seconds'],3),'branches',out['branches'],'search',starts,flush=True);return out


def plant(seed):
    rng=random.Random(seed);pairs=list(itertools.permutations(range(9),2));chart=rng.sample(pairs,72);inverse={x:i for i,x in enumerate(chart)}
    ps=[rng.sample(range(9),9) for _ in range(3)]+[canonical(([1]*6+[3]) if seed%2==0 else ([1]*4+[5]))]
    full=[{x:inverse[act(p,q)] for x,q in enumerate(chart)} for p in ps];maps=[]
    for m,k in zip(full[:3],(26,28,27)):maps.append({x:m[x] for x in rng.sample([x for x in range(68) if m[x]<68],k)})
    m=full[-1];fixed=rng.sample([x for x in range(68) if m[x]==x],8)
    a=next(x for x in rng.sample(range(68),68) if m[x]<68 and m[m[x]]<68 and len({x,m[x],m[m[x]]})==3)
    other=next(x for x in rng.sample(range(68),68) if m[x]<68 and m[x]!=x and x not in (a,m[a],m[m[a]]) and m[x] not in (a,m[a],m[m[a]]))
    maps.append({**{x:x for x in fixed},a:m[a],m[a]:m[m[a]],other:m[other]});replay(maps,dict(enumerate(chart)),ps)
    return dict(seed=seed,chart=chart,actions=ps,maps=maps)


def main():
    assert not (HERE/'result.json').exists();started=time.monotonic();small=mechanics();rng=random.Random(740);tiny=[]
    pairs=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
    for j in range(12):
        q=rng.sample(pairs,6);inverse={x:i for i,x in enumerate(q)};ps=[rng.choice(perms) for _ in range(2)]
        maps=[{x:inverse[act(p,z)] for x,z in enumerate(q)} for p in ps]
        if j>=6:maps[-1]=dict(enumerate([1,0,2,3,4,5]))
        count=sum(all(any(all(act(p,a[x])==a[y] for x,y in m.items()) for p in perms) for m in maps) for a in itertools.permutations(pairs))
        fitted=fit(f'tiny{j:02}',maps,list(range(6)),3,perms,10,1);assert fitted['status']!='UNKNOWN' and ('chart' in fitted)==bool(count)
        tiny.append(dict(maps=maps,charts=count,fit=fitted))
    sources=[plant(740000+i) for i in range(2)];save('sources.json',sources)
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__)];hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
    out=dict(hashes=hashes,mechanics=small,tiny=tiny,sources_sha256=sha(HERE/'sources.json'),phases=[],actual=None,complete=False)
    save('result.json',out);stutters=[canonical(p) for p in small['stutter_types']]
    for i,s in enumerate(sources):
        f=fit(f'source{i}',s['maps'],list(range(68)),9,stutters,120,16);out['phases'].append(f);save('result.json',out)
        if 'chart' not in f:out['stop']='geometry recovery gate failed';break
    else:
        full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
        maps=[dict(zip(full[a][s:e],full[b][t:t+e-s])) for a,s,e,b,t in WINDOWS]
        graph={x:set() for x in range(83)}
        for m in maps:
            for x,y in m.items():graph[x].add(y);graph[y].add(x)
        components=[];todo=set(graph)
        while todo:
            comp={min(todo)};queue=list(comp)
            for x in queue:
                for y in graph[x]-comp:comp.add(y);queue.append(y)
            todo-=comp;components.append(sorted(comp))
        labels=max(components,key=len);assert len(labels)==68
        maps=[{x:y for x,y in m.items() if x in labels} for m in maps];out.update(actual_maps=maps,actual_labels=labels)
        out['actual']=fit('actual',maps,labels,9,stutters,180,16);out['stop']='frozen fits complete'
    out.update(complete=True,seconds=time.monotonic()-started);save('result.json',out)


if __name__=='__main__':main()
