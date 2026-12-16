import hashlib
import heapq
import importlib.util
import itertools
import json
import random
import time
from functools import lru_cache
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_transport_hall/run.py'
spec=importlib.util.spec_from_file_location('frozen_quotient',BASE)
P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
digest=P.digest

@lru_cache(maxsize=4096)
def cached_transpose(matrix,p): return tuple(sum(1<<a for a,row in enumerate(matrix) if row>>b&1) for b in range(p))

def transpose(matrix,p): return cached_transpose(tuple(matrix),p)

def solve(domains,relations,p,name,known=None,budget=600,tiny=False):
    start=time.monotonic(); original_domains=domains[:]; original={pair:rows[:] for pair,rows in relations.items()}
    dom={i:mask for i,mask in enumerate(domains)}; edges={pair:rows[:] for pair,rows in relations.items()}; records=[]; elimination_failure=None
    adjacent={i:set() for i in dom}
    for a,b in edges:
        if a==b:
            dom[a]&=sum(1<<i for i,row in enumerate(edges[a,b]) if row>>i&1)
        else: adjacent[a].add(b); adjacent[b].add(a)
    for pair in list(edges):
        if pair[0]==pair[1]: del edges[pair]
    def oriented(a,b): return edges[a,b] if a<b else transpose(edges[b,a],p)
    queue=[(len(adjacent[v]),v) for v in dom if len(adjacent[v])<=2]; heapq.heapify(queue)
    if any(not mask for mask in dom.values()): elimination_failure='EMPTY_DOMAIN'
    while True:
        if elimination_failure: break
        while queue and (queue[0][1] not in dom or queue[0][0]!=len(adjacent[queue[0][1]])): heapq.heappop(queue)
        if not queue: break
        _,v=heapq.heappop(queue); neighbors=sorted(adjacent[v]); into=[oriented(u,v) for u in neighbors]
        records.append((v,dom[v],neighbors,into))
        if len(neighbors)==1:
            u=neighbors[0]; dom[u]&=sum(1<<a for a in P.bits(dom[u]) if into[0][a]&dom[v])
        elif len(neighbors)==2:
            u,w=neighbors; right=oriented(v,w); composed=[0]*p
            for a in P.bits(dom[u]):
                row=0
                for b in P.bits(into[0][a]&dom[v]): row|=right[b]
                composed[a]=row&dom[w]
            pair=(u,w)
            if pair in edges: composed=[a&b for a,b in zip(composed,edges[pair])]
            edges[pair]=composed; adjacent[u].add(w); adjacent[w].add(u)
        for u in neighbors:
            adjacent[u].remove(v); del edges[tuple(sorted((u,v)))]
            if len(adjacent[u])<=2: heapq.heappush(queue,(len(adjacent[u]),u))
        del adjacent[v]; del dom[v]
        if known is not None:
            assert all(dom[i]>>known[i]&1 for i in neighbors)
            if len(neighbors)==2:
                left,right=neighbors; assert edges[left,right][known[left]]>>known[right]&1
        if any(not dom[i] for i in neighbors): elimination_failure='EMPTY_DOMAIN'
        if time.monotonic()-start>budget: elimination_failure='BUDGET'; break
    profile=dict(original_variables=len(domains),original_edges=len(original),eliminated=len(records),core_variables=len(dom),core_edges=len(edges),
        core_pairs=sum(row.bit_count() for matrix in edges.values() for row in matrix))
    result=dict(status=None,profile=profile,seconds=None,budget=budget,threads=1 if tiny else 16,seed=670,input_sha256=digest([original_domains,[[a,b,rows] for (a,b),rows in sorted(original.items())]]))
    assignment={}
    if elimination_failure:
        result.update(status='INCOMPLETE' if elimination_failure=='BUDGET' else 'ELIMINATION_CONTRADICTION',failure=elimination_failure)
    elif not dom: result['status']='SAT'
    else:
        model=cp_model.CpModel(); variables={i:model.new_int_var_from_domain(cp_model.Domain.from_values(list(P.bits(mask))),f'v{i}') for i,mask in dom.items()}
        for (a,b),matrix in sorted(edges.items()):
            model.add_allowed_assignments([variables[a],variables[b]],[(i,j) for i in P.bits(dom[a]) for j in P.bits(matrix[i]&dom[b])])
        assert not model.validate(); result['model_sha256']=hashlib.sha256(str(model.proto).encode()).hexdigest()
        solver=cp_model.CpSolver(); solver.parameters.num_workers=1 if tiny else 16; solver.parameters.random_seed=670
        solver.parameters.max_time_in_seconds=max(.001,budget-(time.monotonic()-start)); solver.parameters.stop_after_first_solution=True
        solver.parameters.log_search_progress=True; solver.parameters.log_to_stdout=False
        log=[]; solver.log_callback=log.append
        status=solver.solve(model); text=''.join(log); (HERE/(name+'.log')).write_text(text)
        search_lines=[line for line in text.splitlines() if 'Starting search at' in line]
        result.update(status='SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else solver.status_name(status),
            branches=solver.num_branches,conflicts=solver.num_conflicts,native_seconds=solver.wall_time,search_start_lines=search_lines,log_sha256=hashlib.sha256(text.encode()).hexdigest())
        if result['status']=='SAT': assignment={i:solver.value(var) for i,var in variables.items()}
    if result['status']=='SAT':
        for v,mask,neighbors,into in reversed(records):
            allowed=mask
            for u,matrix in zip(neighbors,into): allowed &= matrix[assignment[u]]
            assert allowed; assignment[v]=(allowed&-allowed).bit_length()-1
        values=[assignment[i] for i in range(len(original_domains))]
        assert all(mask>>v&1 for mask,v in zip(original_domains,values))
        assert all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in original.items())
        result.update(assignment=values,assignment_sha256=digest(values))
    result['seconds']=time.monotonic()-start
    return result

def system(rows,param,words,key=None):
    built,profile=P.build(rows,param,words); assert built is not None
    tr,classes,dom,cliques,flags=built; matrices=P.relations(*param)
    edges={pair:matrices[f][0] for pair,f in flags.items()}; known=None
    if key is not None:
        _,states=P.A.A.decode(rows,key,param,True); known={}
        for (v,c),i in classes.items():
            physical=(states[v][c]+tr['depth'][v]*param[2])%param[0]
            assert known.setdefault(i,physical)==physical
        assert all(mask>>known[i]&1 for i,mask in enumerate(dom))
        assert all(matrix[known[a]]>>known[b]&1 for (a,b),matrix in edges.items())
    return dom,edges,known,profile

def tiny():
    rng=random.Random(670100); results=[]
    for case in range(100):
        p=2+case%2; n=4+case%3; domains=[rng.randrange(1,1<<p) for _ in range(n)]; edges={}
        for a in range(n):
            for b in range(a+1,n):
                if case%5==0 or rng.random()<.5: edges[a,b]=[rng.randrange(1<<p) for _ in range(p)]
        valid=[list(xs) for xs in itertools.product(range(p),repeat=n) if all(mask>>x&1 for mask,x in zip(domains,xs)) and all(matrix[xs[a]]>>xs[b]&1 for (a,b),matrix in edges.items())]
        r=solve(domains,edges,p,f'tiny{case}',tiny=True,budget=10)
        assert ('assignment' in r)==bool(valid) and r['status'] not in ('UNKNOWN','INCOMPLETE')
        results.append(dict(domains=domains,relations=[[a,b,m] for (a,b),m in sorted(edges.items())],alphabet=p,valid_count=len(valid),result=r))
    return results

def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def main():
    small=tiny(); save('preflight.json',small); print('100 exact binary-CSP oracles PASS',flush=True); controls=[]
    for name in ['naugam_slot_arrays','naugam_word_transport']:
        src=json.loads((ROOT/'experiments'/name/'source.json').read_bytes()); dom,edges,known,profile=system(src['rows'],P.PARAM,P.WORDS,src['key'])
        r=solve(dom,edges,83,name,known); assert r['status']=='SAT'; controls.append(dict(source=name,rows_sha256=digest(src['rows']),key_sha256=digest(src['key']),result=r))
        print('control',name,r['status'],r['profile'],r['seconds'],flush=True)
    save('controls.json',controls)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in P.A.A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    dom,edges,_,profile=system(rows,P.PARAM,P.WORDS); r=solve(dom,edges,83,'target'); save('target.json',dict(rows_sha256=digest(rows),result=r))
    print('target',r['status'],r['profile'],r['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',BASE,ROOT/'experiments/naugam_word_transport/audit.py',ROOT/'experiments/naugam_trie_recovery/audit.py',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'controls.json',HERE/'target.json']
    paths += [ROOT/'experiments'/name/'source.json' for name in ['naugam_slot_arrays','naugam_word_transport']]
    paths += sorted(HERE.glob('*.log'))
    save('result.json',dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
