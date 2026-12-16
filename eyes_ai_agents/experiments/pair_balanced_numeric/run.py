import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import numpy as np
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
P=module('gram_proposal',ROOT/'experiments/pair_gram_certificates/run.py')
G=module('pair_inverse',ROOT/'experiments/pair_readout/graph.py')
# Frozen source generator and raw-coordinate helpers only; no prior solver is run.
old=ROOT/'experiments/pair_matching_search';sys.path.insert(0,str(old))
X=module('pair_source',old/'run.py');sys.path.pop(0)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,data):(HERE/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def replay(direct,n,chart,permutations):
    pairs=[tuple(p) for p in chart if p is not None]
    assert sorted(pairs)==list(itertools.combinations(range(n),2))
    for m,p in zip(direct,permutations):
        assert sorted(p)==list(range(n))
        for a,b in m.items():
            assert (chart[a] is None)==(chart[b] is None)
            if chart[a] is not None:assert sorted(p[v] for v in chart[a])==chart[b]

def recover(direct,n,total,included,edges):
    adjacency={a:{b for x,y in edges for b in ([y] if x==a else [x] if y==a else [])} for a in included}
    if n>=5:
        try:
            chart,_=G.recover(adjacency,n)
            perms=[G.relative(chart,[(a,b) for a,b in m.items() if a in chart],n) for m in direct]
            full=[list(chart[i]) if i in chart else None for i in range(total)];replay(direct,n,full,perms)
            return dict(chart=full,permutations=perms)
        except (AssertionError,StopIteration):return None
    pairs=list(itertools.combinations(range(n),2));edge_set=set(map(tuple,edges))
    for assignment in itertools.permutations(pairs):
        chart=dict(zip(included,assignment))
        if any(bool(set(chart[a])&set(chart[b]))!=((a,b) in edge_set) for a,b in itertools.combinations(included,2)):continue
        try:perms=[G.relative(chart,[(a,b) for a,b in m.items() if a in chart],n) for m in direct]
        except AssertionError:continue
        full=[list(chart[i]) if i in chart else None for i in range(total)];replay(direct,n,full,perms)
        return dict(chart=full,permutations=perms)
    return None

def build(direct,n,total):
    pairs=list(itertools.combinations(range(total),2));parent={p:p for p in pairs}
    def root(pair):
        pair=tuple(sorted(pair))
        while parent[pair]!=pair:parent[pair]=parent[parent[pair]];pair=parent[pair]
        return pair
    for m in direct:
        for (a,b),(c,d) in itertools.combinations(m.items(),2):
            x,y=root((a,c)),root((b,d))
            if x!=y:parent[max(x,y)]=min(x,y)
    roots=sorted({root(p) for p in pairs});model=cp_model.CpModel()
    variables={r:model.new_bool_var(f'edge{r}') for r in roots};adj={p:variables[root(p)] for p in pairs}
    active=[model.new_bool_var(f'active{i}') for i in range(total)];model.add(sum(active)==n*(n-1)//2)
    for m in direct:
        for a,b in m.items():model.add(active[a]==active[b])
    graph=[set() for _ in range(total)]
    for m in direct:
        for a,b in m.items():graph[a].add(b);graph[b].add(a)
    seen=set();components=[]
    for a in range(total):
        if a in seen:continue
        found={a};todo=[a]
        while todo:
            for b in graph[todo.pop()]-found:found.add(b);todo.append(b)
        seen|=found;components.append(sorted(found))
        if len(found)>total-n*(n-1)//2:
            for b in found:model.add(active[b]==1)
    for (a,b),v in adj.items():model.add(v<=active[a]);model.add(v<=active[b])
    for a in range(total):model.add(sum(adj[tuple(sorted((a,b)))] for b in range(total) if b!=a)==2*(n-2)*active[a])
    return model,active,adj,variables,components

def fit(direct,n,total,name,budget):
    start=time.monotonic();model,active,adj,variables,components=build(direct,n,total)
    trace=[];keys=set();claw_count=gram_count=no_goods=0;status='UNKNOWN';witness=None
    def add_cut(terms,lower=None,upper=None):
        combined={}
        for var,coefficient in terms:combined[var.index]=combined.get(var.index,0)+int(coefficient)
        key=(tuple(sorted((i,c) for i,c in combined.items() if c)),lower,upper)
        if key in keys:return False
        expression=sum(c*model.get_bool_var_from_proto_index(i) for i,c in key[0])
        if lower is not None:model.add(expression>=lower)
        if upper is not None:model.add(expression<=upper)
        keys.add(key);return True
    for iteration in range(2048):
        remaining=budget-(time.monotonic()-start)
        if remaining<=0:break
        solver=cp_model.CpSolver();solver.parameters.num_workers=16 if n==13 else 1
        solver.parameters.random_seed=686;solver.parameters.max_time_in_seconds=remaining
        solver.parameters.cp_model_presolve=(iteration==0)
        solver.parameters.stop_after_first_solution=True;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
        logpath=HERE/f'{name}_{iteration:03d}.log'
        before=time.monotonic();model_hash=hashlib.sha256(str(model.proto).encode()).hexdigest()
        with logpath.open('w',encoding='utf-8') as stream:
            def callback(chunk):stream.write(chunk+'\n');stream.flush()
            solver.log_callback=callback;native_status=solver.solve(model)
        text=logpath.read_text();phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',text)
        presolved=re.search(r'Presolved satisfaction model.*?#Variables:\s*([0-9\x27]+)',text,re.S)
        row=dict(iteration=iteration,status=solver.status_name(native_status),seconds=time.monotonic()-before,native_seconds=solver.wall_time,
                 branches=solver.num_branches,conflicts=solver.num_conflicts,search_start_seconds=float(phase[1]) if phase else None,
                 presolve_enabled=iteration==0,presolved_variables=int(presolved[1].replace("'",'')) if presolved else None,
                 model_sha256=model_hash,variables=len(model.proto.variables),constraints=len(model.proto.constraints),log=logpath.name,log_sha256=sha(logpath),cuts=[])
        trace.append(row)
        if native_status==cp_model.INFEASIBLE:status='NATIVE_INFEASIBLE';break
        if native_status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        included=[a for a,v in enumerate(active) if solver.value(v)];edges=[list(p) for p,v in adj.items() if solver.value(v)]
        row.update(included=included,edges=edges)
        witness=recover(direct,n,total,included,edges)
        if witness is not None:status='WITNESS';break
        neighbors={a:set() for a in range(total)}
        for a,b in edges:neighbors[a].add(b);neighbors[b].add(a)
        order=[(iteration+j)%total for j in range(total)]
        queues={a:iter(itertools.combinations(sorted(neighbors[a]),3)) for a in order};alive=set(order);chosen=0
        while alive and chosen<128:
            for center in order:
                if center not in alive:continue
                found=False
                for leaves in queues[center]:
                    if any(b in neighbors[a] for a,b in itertools.combinations(leaves,2)):continue
                    terms=[(adj[tuple(sorted((center,x)))],1) for x in leaves]+[(adj[a,b],-1) for a,b in itertools.combinations(leaves,2)]
                    if add_cut(terms,upper=2):
                        row['cuts'].append(dict(kind='claw',center=center,leaves=list(leaves)));claw_count+=1;chosen+=1;found=True;break
                if not found:alive.remove(center)
                if chosen>=128:break
        full=P.matrix(total,included,edges);masked=full.copy();used=set()
        for _ in range(16):
            proposal=P.certificate(masked)
            if proposal['status']!='CERTIFICATE':break
            vector=proposal['vector'];support=[i for i,v in enumerate(vector) if v]
            assert not set(support)&used and P.quadratic(full,np.array(vector,np.int64))<0
            terms=[(active[i],2*vector[i]**2) for i in support]+[(adj[i,j],2*vector[i]*vector[j]) for i,j in itertools.combinations(support,2)]
            if add_cut(terms,lower=0):
                row['cuts'].append(dict(kind='gram',vector=vector,value=P.quadratic(full,np.array(vector,np.int64)),support=len(support)));gram_count+=1
            used|=set(support)
            for i in support:masked[i,:]=0;masked[:,i]=0
        if not row['cuts']:
            bits=list(variables.values())+active;model.add_bool_or([b.Not() if solver.value(b) else b for b in bits]);row['no_good']=True;no_goods+=1
        if iteration%20==0:print(json.dumps(dict(phase=name,iteration=iteration,cuts=len(keys),claws=claw_count,grams=gram_count,seconds=time.monotonic()-start)),flush=True)
    result=dict(status=status,seconds=time.monotonic()-start,budget=budget,workers=16 if n==13 else 1,seed=686,hints=0,
                cards=n,total=total,trace=trace,claw_cuts=claw_count,gram_cuts=gram_count,no_goods=no_goods,cut_limit=2048,
                selection='round_robin',presolve_policy='first_call_only',
                relation_classes=len(variables),base_variables=len(model.proto.variables),component_sizes=sorted(map(len,components),reverse=True),direct_sha256=digest(direct),
                branches=sum(r['branches'] for r in trace),conflicts=sum(r['conflicts'] for r in trace))
    if witness is not None:result.update(witness)
    save(name+'_fit.json',result);print(json.dumps(dict(phase=name,status=status,seconds=result['seconds'],candidates=len(trace),claws=claw_count,grams=gram_count)),flush=True)
    return result

def tiny():
    rng=random.Random(686999);pairs=list(itertools.combinations(range(4),2));idx={p:i for i,p in enumerate(pairs)};out=[]
    for k in range(8):
        positions=rng.sample(range(6),6);inverse={p:i for i,p in enumerate(positions)};direct=[]
        for j in range(4):
            p=rng.sample(range(4),4)
            direct.append({a:inverse[idx[tuple(sorted(p[x] for x in pairs[s]))]] for a,s in enumerate(positions)})
        if k>=4:
            direct[0]=dict(enumerate(range(6)));a,b=rng.sample(range(6),2);direct[0][a]=b;direct[0][b]=a
        valid=False
        for chart in itertools.permutations(pairs):
            if all(any(all(tuple(sorted(p[x] for x in chart[a]))==chart[b] for a,b in m.items()) for p in itertools.permutations(range(4))) for m in direct):valid=True;break
        result=fit(direct,4,6,f'tiny{k}',10)
        assert (result['status']=='WITNESS')==valid and result['status'] in ['WITNESS','NATIVE_INFEASIBLE']
        out.append(dict(direct=direct,expected=valid,exhaustive_charts=720,result=result))
    return out

def main():
    paired=json.loads((ROOT/'experiments/pair_linear_graph/source.json').read_bytes())
    fresh=X.plant(688000,[len(m) for m in paired['direct'][:3]])
    save('paired_source.json',paired);save('fresh_source.json',fresh)
    small=tiny();save('preflight.json',small);print('8 tiny complete-oracle decisions PASS',flush=True)
    direct=[{int(k):v for k,v in m.items()} for m in paired['direct']]
    first=fit(direct,13,83,'paired',600);second=target=None
    if first['status']=='WITNESS':second=fit([{int(k):v for k,v in m.items()} for m in fresh['direct']],13,83,'fresh',600)
    gate=first['status']=='WITNESS' and second is not None and second['status']=='WITNESS'
    if gate:
        rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
        target=fit(X.actual_maps(rows),13,83,'target',600)
    files=[ROOT/'data/corpus.json',ROOT/'experiments/pair_linear_graph/source.json',Path(X.__file__),Path(G.__file__),Path(P.__file__),HERE/'PLAN.md',HERE/'run.py',HERE/'preflight.json',HERE/'paired_source.json',HERE/'fresh_source.json',HERE/'paired_fit.json']+sorted(HERE.glob('*.log'))
    if second is not None:files.append(HERE/'fresh_fit.json')
    if target is not None:files.append(HERE/'target_fit.json')
    save('result.json',dict(paired_pass=first['status']=='WITNESS',fresh_admitted=second is not None,source_gate=gate,target_admitted=target is not None,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}))

if __name__=='__main__':main()
