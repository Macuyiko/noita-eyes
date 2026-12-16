import hashlib
import heapq
import importlib.util
import itertools
import json
import random
import re
import time
from functools import lru_cache
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_transport_hall/run.py'
spec=importlib.util.spec_from_file_location('frozen_quotient',BASE)
P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
A=P.A.A; digest=A.digest; PARAM=(83,33,8,41); TRAIN=A.TRAIN; RESERVE=A.RESERVE; WORDS=A.WORDS

def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

@lru_cache(maxsize=4096)
def inverse(matrix,p): return tuple(sum(1<<a for a,row in enumerate(matrix) if row>>b&1) for b in range(p))

def project(domains,relations,p,keep,known=None):
    dom={i:mask for i,mask in enumerate(domains)}; edges={pair:matrix[:] for pair,matrix in relations.items()}; adjacent={i:set() for i in dom}; records=[]
    for (a,b),matrix in list(edges.items()):
        if a==b: dom[a]&=sum(1<<i for i,row in enumerate(matrix) if row>>i&1); del edges[a,b]
        else: adjacent[a].add(b); adjacent[b].add(a)
    def oriented(a,b): return edges[a,b] if a<b else inverse(tuple(edges[b,a]),p)
    queue=[(len(adjacent[v]),v) for v in dom if v not in keep and len(adjacent[v])<=2]; heapq.heapify(queue)
    failure=any(not mask for mask in dom.values())
    while queue and not failure:
        degree,v=heapq.heappop(queue)
        if v not in dom or degree!=len(adjacent[v]): continue
        neighbors=sorted(adjacent[v]); into=[oriented(u,v) for u in neighbors]; records.append((v,dom[v],neighbors,into))
        if len(neighbors)==1:
            u=neighbors[0]; dom[u]&=sum(1<<a for a in P.bits(dom[u]) if into[0][a]&dom[v])
        elif len(neighbors)==2:
            u,w=neighbors; right=oriented(v,w); matrix=[0]*p
            for a in P.bits(dom[u]):
                mask=0
                for b in P.bits(into[0][a]&dom[v]): mask|=right[b]
                matrix[a]=mask&dom[w]
            if (u,w) in edges: matrix=[a&b for a,b in zip(matrix,edges[u,w])]
            edges[u,w]=matrix; adjacent[u].add(w); adjacent[w].add(u)
        for u in neighbors:
            adjacent[u].remove(v); del edges[tuple(sorted((u,v)))]
            if u not in keep and len(adjacent[u])<=2: heapq.heappush(queue,(len(adjacent[u]),u))
        del adjacent[v]; del dom[v]; failure=any(not dom[u] for u in neighbors)
        if known is not None:
            assert all(dom[u]>>known[u]&1 for u in neighbors)
            if len(neighbors)==2:
                left,right=neighbors; assert edges[left,right][known[left]]>>known[right]&1
    return dom,edges,records,failure

def master(domains,relations,p,roots,couplings,name,remaining,known=None,tiny=False):
    start=time.monotonic(); keep=set(roots)
    for head,before,after,_,_ in couplings: keep.update([head,before,after])
    dom,edges,records,failure=project(domains,relations,p,keep,known)
    result=dict(status=None,projection_seconds=time.monotonic()-start,eliminated=len(records),core_variables=len(dom),core_edges=len(edges),learned_couplings=len(couplings),hints=0)
    if failure: result['status']='PROJECTION_EMPTY'; return result
    model=cp_model.CpModel(); variables={i:model.new_int_var_from_domain(cp_model.Domain.from_values(list(P.bits(mask))),f'v{i}') for i,mask in dom.items()}
    if len(roots)>1: model.add_all_different([variables[i] for i in roots])
    for (a,b),matrix in sorted(edges.items()):
        model.add_allowed_assignments([variables[a],variables[b]],[(i,j) for i in P.bits(dom[a]) for j in P.bits(matrix[i]&dom[b])])
    cache={}
    def shifted(i,delta):
        key=(i,delta%p)
        if key not in cache:
            var=model.new_int_var(0,p-1,f'shift{i}_{delta}'); model.add_modulo_equality(var,variables[i]+delta,p); cache[key]=var
        return cache[key]
    for j,(head,before,after,d,s) in enumerate(couplings):
        h,b,a=variables[head],variables[before],variables[after]; partner=shifted(head,d); passive=shifted(before,s); moved=shifted(head,s)
        touch=model.new_bool_var(f'touch{j}'); model.add(b!=h)
        model.add(b==partner).only_enforce_if(touch); model.add(b!=partner).only_enforce_if(touch.Not())
        model.add(a==moved).only_enforce_if(touch); model.add(a==passive).only_enforce_if(touch.Not())
    assert not model.validate(); result.update(variables=len(model.proto.variables),constraints=len(model.proto.constraints),model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest())
    solver=cp_model.CpSolver(); solver.parameters.num_workers=1 if tiny else 16; solver.parameters.random_seed=671
    solver.parameters.max_time_in_seconds=max(.001,remaining-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
    solver.parameters.log_search_progress=True; solver.parameters.log_to_stdout=False
    path=HERE/(name+'.log')
    with path.open('w') as log:
        def callback(chunk): log.write(chunk+'\n'); log.flush()
        solver.log_callback=callback
        status=solver.solve(model)
    result.update(status=solver.status_name(status),native_seconds=solver.wall_time,seconds=time.monotonic()-start,
        workers=solver.parameters.num_workers,seed=671,branches=solver.num_branches,conflicts=solver.num_conflicts,
        log_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    text=path.read_text(); phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',text)
    result['search_start_seconds']=float(phase[1]) if phase else None
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        assignment={i:solver.value(var) for i,var in variables.items()}
        for v,mask,neighbors,into in reversed(records):
            allowed=mask
            for u,matrix in zip(neighbors,into): allowed&=matrix[assignment[u]]
            assert allowed; assignment[v]=(allowed&-allowed).bit_length()-1
        values=[assignment[i] for i in range(len(domains))]
        assert all(mask>>value&1 for mask,value in zip(domains,values))
        assert all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in relations.items())
        assert len({values[i] for i in roots})==len(roots)
        for head,before,after,d,s in couplings:
            h,b,a=values[head],values[before],values[after]
            assert b!=h and a==((h if b==(h+d)%p else b)+s)%p
        result.update(assignment=values,assignment_sha256=digest(values))
    return result

def setup(rows,param,words,key=None):
    built,profile=P.build(rows,param,words)
    if built is None: return None,profile
    tr,classes,dom,cliques,flags=built; matrices=P.relations(*param); edges={pair:matrices[f][0] for pair,f in flags.items()}
    roots=[classes[0,c] for c in sorted(tr['live'][0])]; known=None
    if key is not None:
        ops,states=A.decode(rows,key,param,True); assert ops is not None
        known={}
        for (v,c),i in classes.items():
            value=(states[v][c]+tr['depth'][v]*param[2])%param[0]; assert known.setdefault(i,value)==value
        assert all(mask>>known[i]&1 for i,mask in enumerate(dom))
        assert all(matrix[known[a]]>>known[b]&1 for (a,b),matrix in edges.items())
    return (tr,classes,dom,edges,roots,known),profile

def recovery(rows,param,words,name,key_check=None,budget=600):
    start=time.monotonic(); built,profile=setup(rows,param,words,key_check)
    common=dict(input_sha256=digest(rows),parameter=param,words=words,budget=budget,seed=671,workers=16 if param[0]==83 else 1,profile=profile)
    if built is None: return dict(**common,status=profile['status'],seconds=time.monotonic()-start)
    tr,classes,dom,edges,roots,known=built; p,d,s,k=param; learned=set(); trace=[]; status='ITERATION_CAP'
    for iteration in range(64):
        remaining=budget-(time.monotonic()-start)
        if remaining<=0: status='BUDGET'; break
        couplings=[]
        for w in sorted(learned):
            v,eye=tr['parent'][w]
            for c in sorted(tr['live'][w]):
                if c!=eye: couplings.append((classes[v,eye],classes[v,c],classes[w,c],d,s))
        if known is not None:
            for h,b,a,dd,ss in couplings: assert known[b]!=known[h] and known[a]==((known[h] if known[b]==(known[h]+dd)%p else known[b])+ss)%p
        save(name+'_checkpoint.json',dict(iteration=iteration,learned_edges=sorted(learned),remaining_seconds=remaining,state='BEFORE_MASTER'))
        r=master(dom,edges,p,roots,couplings,f'{name}_{iteration:02}',remaining,known,tiny=p!=83)
        item=dict(iteration=iteration,learned_edges=sorted(learned),result=r); trace.append(item)
        if 'assignment' not in r: status=r['status']; save(name+'_trace.json',trace); break
        values=r['assignment']; key=[None]*p
        for c in sorted(tr['live'][0]): key[values[classes[0,c]]]=c
        missing_cards=iter(c for c in range(p) if c not in tr['live'][0])
        for i,c in enumerate(key):
            if c is None: key[i]=next(missing_cards)
        decoded,_=A.decode(rows,key,param)
        physical=decoded is not None and all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l] for a,u,b,v,l in words)
        item.update(candidate_key=key,candidate_key_sha256=digest(key),physical_pass=physical)
        if physical:
            status='PHYSICAL_KEY'; save(name+'_trace.json',trace)
            return dict(**common,status=status,seconds=time.monotonic()-start,key=key,key_freeze_sha256=digest(key),decoded=decoded,iterations=len(trace),trace_sha256=digest(trace))
        failures=[]
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; head=values[classes[v,eye]]; partner=(head+d)%p
            for c in tr['live'][w]:
                if c==eye: continue
                before,after=values[classes[v,c]],values[classes[w,c]]
                if before==head or after!=((head if before==partner else before)+s)%p:
                    assert w not in learned; failures.append(w); break
        assert failures,'nonphysical candidate without a missing exact transition'
        selected=sorted(failures,key=lambda w:(tr['depth'][w],tr['parent'][w][0],w))[:16]
        item.update(failing_edges=failures,selected_edges=selected); learned.update(selected); save(name+'_trace.json',trace)
        save(name+'_checkpoint.json',dict(iteration=iteration,learned_edges=sorted(learned),state='AFTER_MASTER',elapsed_seconds=time.monotonic()-start))
        if p==83: print(name,'iteration',iteration,'master',r['seconds'],'core',r['core_variables'],'learned_edges',len(learned),'elapsed',time.monotonic()-start,flush=True)
    return dict(**common,status=status,seconds=time.monotonic()-start,iterations=len(trace),trace_sha256=digest(trace))

def source(rows):
    rng=random.Random(671000); key=rng.sample(range(83),83); tr=A.trie(rows); parent=list(range(len(tr['parent'])))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    classes=[root(v) for v in range(len(parent))]; neighbors={i:set() for i in classes[1:]}
    for children in tr['children']:
        cs=[classes[w] for w in children.values()]; assert len(cs)==len(set(cs))
        for c in cs: neighbors[c].update(set(cs)-{c})
    assert max(map(len,neighbors.values()))<41; draws={}; chosen={}
    for c in sorted(neighbors):
        draws[c]=rng.randrange(41); forbidden={chosen[q] for q in neighbors[c] if q in chosen}
        chosen[c]=next((draws[c]+j)%41 for j in range(41) if (draws[c]+j)%41 not in forbidden)
    inputs=[[chosen[classes[w]] for w in path] for path in tr['paths']]; generated=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            row.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        generated.append(row)
    assert A.trie(generated)['paths']==tr['paths'] and A.decode(generated,key,PARAM)[0]==inputs
    coverage=dict(full_eyes=len({c for row in generated for c in row}),train_eyes=len({c for p in TRAIN for c in generated[p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    return dict(seed=671000,key=key,inputs=inputs,rows=generated,draws=sorted(draws.items()),chosen=sorted(chosen.items()),coverage=coverage,
        source_sha256=digest(generated),input_sha256=digest(inputs),key_sha256=digest(key),full_topology_exposed=True)

def preflight():
    rng=random.Random(671100); binary=[]
    for case in range(100):
        p=2+case%2; n=4+case%3; dom=[rng.randrange(1,1<<p) for _ in range(n)]; edges={}
        for a in range(n):
            for b in range(a+1,n):
                if case%5==0 or rng.random()<.5: edges[a,b]=[rng.randrange(1<<p) for _ in range(p)]
        roots=[0,1]; count=0
        for values in itertools.product(range(p),repeat=n):
            if values[0]!=values[1] and all(mask>>v&1 for mask,v in zip(dom,values)) and all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in edges.items()): count+=1
        r=master(dom,edges,p,roots,[],f'tiny_binary{case}',10,tiny=True)
        assert ('assignment' in r)==bool(count) and r['status'] not in ('UNKNOWN','INCOMPLETE')
        binary.append(dict(domains=dom,relations=[[a,b,m] for (a,b),m in sorted(edges.items())],roots=roots,alphabet=p,valid_count=count,result=r))
    saved=json.loads((ROOT/'experiments/naugam_word_transport/preflight.json').read_bytes())['cases']; physical=[]; candidates=0; admitted=0
    for j,case in enumerate(saved):
        valid=[]; rows,param,words=case['rows'],case['parameter'],case['words']
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops,_=A.decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words): valid.append(list(key))
        assert len(valid)==case['valid_key_count']; admitted+=len(valid)
        r=recovery(rows,param,words,f'tiny_physical{j}',valid[0] if valid else None,budget=10)
        assert ('key' in r)==bool(valid) and r['status'] not in ('UNKNOWN','BUDGET','ITERATION_CAP')
        physical.append(dict(rows=rows,parameter=param,words=words,valid_key_count=len(valid),result=r,trace=f'tiny_physical{j}_trace.json'))
    return dict(binary=binary,physical=physical,enumerated_physical_keys=candidates,valid_physical_keys=admitted)

def main():
    small=preflight(); save('preflight.json',small); print('100 binary +12 physical tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=source(rows); save('source.json',src); print('source coverage',src['coverage'],flush=True)
    admitted=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41
    control=target=None; gate=False
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        r=recovery([src['rows'][p] for p in TRAIN],PARAM,words,'control',src['key']); mapping=None
        if 'key' in r:
            forward={}; back={}; valid=True
            for p,ops in zip(TRAIN,r['decoded']):
                for a,b in zip(ops,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in back and back[b]!=a: valid=False
                    forward[a]=b; back[b]=a
            if valid: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; frozen=digest(pairs)
        decoded=A.decode(src['rows'],r['key'],PARAM)[0] if 'key' in r else None
        aligned=[[mapping.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        assert digest(pairs)==frozen; gate=aligned==[src['inputs'][p] for p in RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=frozen,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        save('control.json',control); print('control',r['status'],r['seconds'],'gate',gate,flush=True)
        if gate:
            r=recovery([rows[p] for p in TRAIN],PARAM,words,'target'); target=dict(result=r,full_decoded=A.decode(rows,r['key'],PARAM)[0] if 'key' in r else None,retrospective=True)
            save('target.json',target); print('target',r['status'],r['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',BASE,ROOT/'experiments/naugam_word_transport/audit.py',ROOT/'experiments/naugam_trie_recovery/audit.py',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    paths+=sorted(HERE.glob('*_trace.json'))+sorted(HERE.glob('*.log'))+sorted(HERE.glob('*_checkpoint.json'))
    if control is not None: paths.append(HERE/'control.json')
    if target is not None: paths.append(HERE/'target.json')
    save('result.json',dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
