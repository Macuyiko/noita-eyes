import argparse
from collections import deque
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys
import time
import numpy as np
import pycryptosat
from encoding import CNF,psd_catalogue

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
P=module('frozen_gram',ROOT/'experiments/pair_gram_certificates/run.py')
G=module('frozen_pair_inverse',ROOT/'experiments/pair_readout/graph.py')
old=ROOT/'experiments/pair_matching_search';sys.path.insert(0,str(old));X=module('frozen_pair_source',old/'run.py');sys.path.pop(0)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value):(HERE/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')

def recover(direct,n,total,included,edges):
    neighbors={i:set() for i in included}
    for a,b in edges:neighbors[a].add(b);neighbors[b].add(a)
    if n>=5:
        try:
            chart,_=G.recover(neighbors,n);perms=[G.relative(chart,[(a,b) for a,b in m.items() if a in chart],n) for m in direct]
            full=[list(chart[i]) if i in chart else None for i in range(total)];replay(direct,n,full,perms)
            return dict(chart=full,permutations=perms)
        except (AssertionError,StopIteration):return None
    edge_set=set(map(tuple,edges))
    for assignment in itertools.permutations(itertools.combinations(range(n),2)):
        chart=dict(zip(included,assignment))
        if any(bool(set(chart[a])&set(chart[b]))!=((a,b) in edge_set) for a,b in itertools.combinations(included,2)):continue
        try:perms=[G.relative(chart,[(a,b) for a,b in m.items() if a in chart],n) for m in direct]
        except AssertionError:continue
        full=[list(chart[i]) if i in chart else None for i in range(total)];replay(direct,n,full,perms)
        return dict(chart=full,permutations=perms)
    return None

def replay(direct,n,chart,perms):
    assert sorted(tuple(p) for p in chart if p is not None)==list(itertools.combinations(range(n),2))
    for m,p in zip(direct,perms):
        assert sorted(p)==list(range(n))
        for a,b in m.items():
            assert (chart[a] is None)==(chart[b] is None)
            if chart[a] is not None:assert sorted(p[x] for x in chart[a])==chart[b]

def build(direct,n,total,encoder):
    pairs=list(itertools.combinations(range(total),2));parent={p:p for p in pairs}
    def root(p):
        p=tuple(sorted(p))
        while parent[p]!=p:parent[p]=parent[parent[p]];p=parent[p]
        return p
    for m in direct:
        for (a,b),(c,d) in itertools.combinations(m.items(),2):
            x,y=root((a,c)),root((b,d))
            if x!=y:parent[max(x,y)]=min(x,y)
    roots=sorted({root(p) for p in pairs});variables={r:encoder.new(True) for r in roots}
    adj={p:variables[root(p)] for p in pairs};active=[encoder.new(True) for _ in range(total)]
    _,components=X.partitions(direct,total,total-n*(n-1)//2)
    for c in components:
        if len(c)>total-n*(n-1)//2:
            for a in c:encoder.clause([active[a]])
    for m in direct:
        for a,b in m.items():encoder.clause([-active[a],active[b]]);encoder.clause([active[a],-active[b]])
    for (a,b),v in adj.items():encoder.clause([-v,active[a]]);encoder.clause([-v,active[b]])
    encoder.threshold([(a,1) for a in active],n*(n-1)//2)
    encoder.threshold([(-a,1) for a in active],total-n*(n-1)//2)
    for a in range(total):
        terms=[(adj[tuple(sorted((a,b)))],1) for b in range(total) if b!=a]
        encoder.threshold(terms,2*(n-2),active[a]);encoder.threshold([(v,-c) for v,c in terms],-2*(n-2),active[a])
    return active,adj,variables,components

def graph_check(included,edges,direct,n,total):
    included=set(included);neighbors={a:set() for a in range(total)}
    assert len(included)==n*(n-1)//2
    for a,b in edges:neighbors[a].add(b);neighbors[b].add(a)
    assert all(len(neighbors[a])==(2*(n-2) if a in included else 0) for a in range(total))
    for m in direct:
        assert all((a in included)==(b in included) for a,b in m.items())
        for (a,b),(c,d) in itertools.combinations(m.items(),2):assert (c in neighbors[a])==(d in neighbors[b])
    return neighbors

def fit(direct,n,total,name,budget,catalogue):
    start=time.monotonic();encoder=CNF(HERE/(name+'.cnf'),16 if n==13 else 1)
    active,adj,variables,components=build(direct,n,total,encoder);base=encoder.checkpoint();base_seconds=time.monotonic()-start
    trace=[];learned=set();claw_count=gram_count=pattern_clauses=nogoods=0;status='UNKNOWN';witness=None
    def add_pattern(lits):
        key=tuple(sorted(set(lits)))
        if any(-x in key for x in key) or key in learned:return False
        encoder.clause(key);learned.add(key);return True
    for iteration in range(2048):
        remaining=budget-(time.monotonic()-start)
        if remaining<=0:break
        before=encoder.checkpoint();native_start=time.monotonic();answer,solution=encoder.solver.solve(time_limit=max(.001,remaining))
        row=dict(iteration=iteration,status='SAT' if answer is True else 'UNSAT' if answer is False else 'UNKNOWN',native_seconds=time.monotonic()-native_start,
                 checkpoint=before,cuts=[]);trace.append(row)
        if answer is False:status='NATIVE_UNSAT';break
        if answer is not True:break
        included=[i for i,v in enumerate(active) if solution[v]];edges=[list(p) for p,v in adj.items() if solution[v]]
        neighbors=graph_check(included,edges,direct,n,total);row.update(included=included,edges=edges)
        witness=recover(direct,n,total,included,edges)
        if witness is not None:status='WITNESS';break
        encoding_start=time.monotonic()
        order=[(iteration+j)%total for j in range(total)]
        queues={a:iter(itertools.combinations(sorted(neighbors[a]),3)) for a in order};alive=set(order);chosen=0
        while alive and chosen<128:
            for center in order:
                if center not in alive:continue
                found=False
                for leaves in queues[center]:
                    if any(b in neighbors[a] for a,b in itertools.combinations(leaves,2)):continue
                    clause=[-adj[tuple(sorted((center,a)))] for a in leaves]+[adj[a,b] for a,b in itertools.combinations(leaves,2)]
                    if add_pattern(clause):
                        row['cuts'].append(dict(kind='claw',center=center,leaves=list(leaves)));claw_count+=1;chosen+=1;found=True;break
                if not found:alive.remove(center)
                if chosen>=128:break
        full=P.matrix(total,included,edges);masked=full.copy();used=set()
        for _ in range(16):
            cert=P.certificate(masked)
            if cert['status']!='CERTIFICATE':break
            support=[i for i,v in enumerate(cert['vector']) if v];assert not used&set(support)
            vector=cert['vector'];assert P.quadratic(full,np.array(vector,np.int64))<0
            localpairs=list(itertools.combinations(support,2));current=sum((1<<j) for j,(a,b) in enumerate(localpairs) if b in neighbors[a])
            masks=catalogue[str(len(support))] if len(support)<=5 else [current];added=0
            for pattern in masks:
                clause=[-adj[a,b] if pattern>>j&1 else adj[a,b] for j,(a,b) in enumerate(localpairs)]
                added+=int(add_pattern(clause))
            row['cuts'].append(dict(kind='gram_patterns',support=support,vector=vector,value=P.quadratic(full,np.array(vector,np.int64)),
                                    observed_mask=current,compiled_all_small=len(support)<=5,added_clauses=added))
            gram_count+=1;pattern_clauses+=added;used|=set(support)
            for i in support:masked[i,:]=0;masked[:,i]=0
        if not row['cuts']:
            primary=list(variables.values())+active;encoder.clause([-v if solution[v] else v for v in primary]);row['no_good']=True;nogoods+=1
        row['encoding_seconds']=time.monotonic()-encoding_start
        if iteration%20==0:print(json.dumps(dict(phase=name,iteration=iteration,claws=claw_count,gram_supports=gram_count,clauses=encoder.clauses,seconds=time.monotonic()-start)),flush=True)
        if encoder.variables>2000000 or encoder.clauses>8000000:status='UNKNOWN_LIMIT';break
    final=encoder.checkpoint();encoder.close()
    result=dict(status=status,seconds=time.monotonic()-start,budget=budget,cards=n,total=total,workers=encoder.threads,
                solver_version=pycryptosat.__version__,solver_objects=1,seed_override=None,hints=0,trace=trace,base=base,final=final,base_encoding_seconds=base_seconds,
                claw_cuts=claw_count,gram_supports=gram_count,gram_pattern_clauses=pattern_clauses,no_goods=nogoods,relation_classes=len(variables),
                component_sizes=sorted(map(len,components),reverse=True),direct_sha256=digest(direct),
                native_seconds=sum(r['native_seconds'] for r in trace),cut_encoding_seconds=sum(r.get('encoding_seconds',0) for r in trace),
                variable_ids=dict(roots=[list(r) for r in variables],relations=list(variables.values()),active=active))
    if witness is not None:result.update(witness)
    save(name+'_fit.json',result);print(json.dumps(dict(phase=name,status=status,seconds=result['seconds'],candidates=len(trace),claws=claw_count,gram_supports=gram_count,clauses=final['clauses'])),flush=True)
    return result

def preflight():
    catalogue=psd_catalogue();save('catalogue.json',catalogue);rng=random.Random(687999);tests=[]
    for k in range(16):
        encoder=CNF();n=1+k%8;variables=[encoder.new(True) for _ in range(n)];guard=encoder.new(True)
        terms=[(rng.choice(variables)*rng.choice([-1,1]),rng.randrange(-5,6)) for _ in range(n+2)];bound=rng.randrange(-8,9)
        encoder.threshold(terms,bound,guard);answers=[]
        for values in itertools.product((False,True),repeat=n+1):
            state={var:v for var,v in zip(variables+[guard],values)}
            expected=not state[guard] or sum(c*int(state[abs(lit)]==(lit>0)) for lit,c in terms)>=bound
            answer,_=encoder.solver.solve(assumptions=[v if state[v] else -v for v in variables+[guard]],time_limit=2)
            assert answer is expected;answers.append(answer)
        tests.append(dict(variables=variables,guard=guard,terms=terms,bound=bound,answers=answers,clauses=encoder.memory_clauses,nodes=encoder.memory_nodes,pb=encoder.memory_pb))
        encoder.close()
    probe=CNF(threads=16);v=probe.new(True);probe.clause([v]);a=probe.solver.solve()[0];probe.clause([-v]);b=probe.solver.solve()[0];assert (a,b)==(True,False);probe.close()
    save('encoding_tests.json',dict(status='PASS',cases=tests,incremental_answers=[a,b]))
    oldtiny=json.loads((ROOT/'experiments/pair_linear_graph/preflight.json').read_bytes());small=[]
    for i,c in enumerate(oldtiny):
        direct=[{int(k):v for k,v in m.items()} for m in c['direct']];result=fit(direct,4,6,f'tiny{i}',10,catalogue)
        assert (result['status']=='WITNESS')==c['expected'] and result['status'] in ['WITNESS','NATIVE_UNSAT']
        small.append(dict(direct=direct,expected=c['expected'],result=result))
    save('preflight.json',small)
    paired=json.loads((ROOT/'experiments/pair_linear_graph/source.json').read_bytes());fresh=X.plant(687000,[len(m) for m in paired['direct'][:3]])
    save('paired_source.json',paired);save('fresh_source.json',fresh)
    print(json.dumps(dict(preflight='PASS',bdd_cases=16,catalogue_sizes={k:len(v) for k,v in catalogue.items()},tiny=8)),flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['preflight','search']);args=parser.parse_args()
    if args.phase=='preflight':preflight();return
    catalogue=json.loads((HERE/'catalogue.json').read_bytes());paired=json.loads((HERE/'paired_source.json').read_bytes());fresh=json.loads((HERE/'fresh_source.json').read_bytes())
    direct=[{int(k):v for k,v in m.items()} for m in paired['direct']]
    first=fit(direct,13,83,'paired',600,catalogue);second=target=None
    if first['status']=='WITNESS':second=fit([{int(k):v for k,v in m.items()} for m in fresh['direct']],13,83,'fresh',600,catalogue)
    gate=first['status']=='WITNESS' and second is not None and second['status']=='WITNESS'
    if gate:
        rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
        target=fit(X.actual_maps(rows),13,83,'target',600,catalogue)
    files=[ROOT/'data/corpus.json',Path(X.__file__),Path(G.__file__),Path(P.__file__)]+[HERE/n for n in ['PLAN.md','encoding.py','run.py','catalogue.json','encoding_tests.json','preflight.json','paired_source.json','fresh_source.json']]
    files+=list(HERE.glob('*.cnf'))+list(HERE.glob('*.jsonl'))+list(HERE.glob('*_fit.json'))
    save('result.json',dict(paired_pass=first['status']=='WITNESS',fresh_admitted=second is not None,source_gate=gate,target_admitted=target is not None,
                          hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}))

if __name__=='__main__':main()
