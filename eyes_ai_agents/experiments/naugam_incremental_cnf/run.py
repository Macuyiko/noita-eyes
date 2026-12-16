import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
import pycryptosat

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/naugam_lazy_swaps/run.py'
spec=importlib.util.spec_from_file_location('frozen_projection',HELPER)
R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
A=R.A; P=R.P; digest=A.digest; PARAM=R.PARAM; WORDS=R.WORDS; TRAIN=R.TRAIN; RESERVE=R.RESERVE

def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

class CNF:
    def __init__(self,domains,p,name,threads=16):
        self.solver=pycryptosat.Solver(threads=threads); self.p=p; self.domains=domains; self.threads=threads
        self.variables=0; self.clauses=0; self.integer={}; self.excluded={}; self.relations={}; self.couplings=set(); self.digest=hashlib.sha256()
        self.file=(HERE/(name+'.cnf')).open('wb')
    def new(self): self.variables+=1; return self.variables
    def clause(self,lits):
        assert all(lit and abs(lit)<=self.variables for lit in lits)
        raw=(' '.join(map(str,lits))+' 0\n').encode(); self.digest.update(raw); self.file.write(raw)
        self.solver.add_clause(lits); self.clauses+=1
    def amo(self,lits):
        if len(lits)<2: return
        if len(lits)==2: self.clause([-lits[0],-lits[1]]); return
        auxiliary=[self.new() for _ in range(len(lits)-1)]; self.clause([-lits[0],auxiliary[0]])
        for i in range(1,len(lits)-1):
            self.clause([-lits[i],auxiliary[i]]); self.clause([-auxiliary[i-1],auxiliary[i]]); self.clause([-lits[i],-auxiliary[i-1]])
        self.clause([-lits[-1],-auxiliary[-1]])
    def ensure(self,i):
        if i not in self.integer:
            self.integer[i]={a:self.new() for a in P.bits(self.domains[i])}; self.excluded[i]=0
            values=list(self.integer[i].values()); self.clause(values); self.amo(values)
        return self.integer[i]
    def lit(self,i,a): return self.ensure(i).get(a,0)
    def restrict(self,i,mask):
        literals=self.ensure(i); forbidden=self.domains[i]&~mask&~self.excluded[i]
        for a in P.bits(forbidden): self.clause([-literals[a]])
        self.excluded[i]|=forbidden
    def root_injective(self,roots):
        for i in roots: self.ensure(i)
        for a in range(self.p): self.amo([self.integer[i][a] for i in roots if a in self.integer[i]])
    def relation(self,a,b,matrix):
        assert a<b
        self.ensure(a); self.ensure(b); key=(a,b); old=self.relations.get(key)
        combined=[x&y for x,y in zip(old,matrix)] if old is not None else list(matrix)
        if old==combined: return
        for left,right,rows in [(a,b,combined),(b,a,R.inverse(tuple(combined),self.p))]:
            for value,lit in self.integer[left].items():
                support=[r for j,r in self.integer[right].items() if rows[value]>>j&1]
                self.clause([-lit]+support)
        self.relations[key]=combined
    def coupling(self,h,b,a,d,s):
        key=(h,b,a,d,s)
        if key in self.couplings: return
        self.couplings.add(key); self.ensure(h); self.ensure(b); self.ensure(a); touch=self.new()
        for head,hlit in self.integer[h].items():
            same=self.lit(b,head)
            if same: self.clause([-hlit,-same])
            partner=self.lit(b,(head+d)%self.p)
            if partner: self.clause([-hlit,-partner,touch])
            self.clause([-touch,-hlit]+([partner] if partner else []))
            moved=self.lit(a,(head+s)%self.p)
            self.clause([-touch,-hlit]+([moved] if moved else []))
        for before,blit in self.integer[b].items():
            passive=self.lit(a,(before+s)%self.p)
            self.clause([-blit,touch]+([passive] if passive else []))
    def snapshot(self):
        self.file.flush()
        return dict(boolean_variables=self.variables,clauses=self.clauses,cnf_bytes=self.file.tell(),model_sha256=self.digest.hexdigest(),
                    declared_integer_variables=len(self.integer),distinct_couplings=len(self.couplings))
    def solve(self,seconds,assumptions=None):
        if assumptions is None: return self.solver.solve(time_limit=max(.001,seconds))
        return self.solver.solve(assumptions=assumptions,time_limit=max(.001,seconds))
    def values(self,solution):
        out={}
        for i,encoded in self.integer.items():
            true=[a for a,lit in encoded.items() if solution[lit]]; assert len(true)==1; out[i]=true[0]
        return out
    def close(self): self.file.close()

def master(encoder,dom,edges,roots,couplings,known,remaining):
    start=time.monotonic(); keep=set(roots)|set(encoder.integer)
    for h,b,a,d,s in couplings: keep.update([h,b,a])
    projected,relations,records,failure=R.project(dom,edges,encoder.p,keep,known)
    common=dict(core_variables=len(projected),core_edges=len(relations),eliminated=len(records),learned_couplings=len(couplings),hints=0,
        solver_engine='CryptoMiniSat',solver_version=pycryptosat.__version__,workers=encoder.threads,seed_override=None)
    if failure: return dict(**common,status='PROJECTION_EMPTY',seconds=time.monotonic()-start)
    for i,mask in projected.items(): encoder.restrict(i,mask)
    for (a,b),matrix in sorted(relations.items()): encoder.relation(a,b,matrix)
    for args in couplings: encoder.coupling(*args)
    common.update(encoder.snapshot()); common['encoding_seconds']=time.monotonic()-start
    if common['encoding_seconds']>=remaining: return dict(**common,status='BUDGET_ENCODING',seconds=time.monotonic()-start)
    before=time.monotonic(); status,solution=encoder.solve(remaining-common['encoding_seconds'])
    result=dict(**common,status='SAT' if status is True else 'UNSAT' if status is False else 'UNKNOWN',native_seconds=time.monotonic()-before)
    if status is True:
        assignment=encoder.values(solution)
        for v,mask,neighbors,into in reversed(records):
            allowed=mask
            for u,matrix in zip(neighbors,into): allowed&=matrix[assignment[u]]
            assert allowed; assignment[v]=(allowed&-allowed).bit_length()-1
        values=[assignment[i] for i in range(len(dom))]
        assert all(mask>>v&1 for mask,v in zip(dom,values)) and all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in edges.items())
        assert len({values[i] for i in roots})==len(roots)
        for h,b,a,d,s in couplings: assert values[b]!=values[h] and values[a]==((values[h] if values[b]==(values[h]+d)%encoder.p else values[b])+s)%encoder.p
        result.update(assignment=values,assignment_sha256=digest(values))
    result['seconds']=time.monotonic()-start; return result

def recovery(rows,param,words,name,key_check=None,budget=600):
    start=time.monotonic(); built,profile=R.setup(rows,param,words,key_check)
    common=dict(input_sha256=digest(rows),parameter=param,words=words,budget=budget,workers=16 if param[0]==83 else 1,profile=profile,
        solver_engine='CryptoMiniSat',solver_version=pycryptosat.__version__,seed_override=None)
    if built is None: return dict(**common,status=profile['status'],seconds=time.monotonic()-start)
    tr,classes,dom,edges,roots,known=built; p,d,s,k=param; encoder=CNF(dom,p,name,common['workers']); encoder.root_injective(roots)
    learned=set(); trace=[]; status='ITERATION_CAP'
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
        save(name+'_checkpoint.json',dict(iteration=iteration,learned_edges=sorted(learned),remaining_seconds=remaining,state='BEFORE_MASTER',**encoder.snapshot()))
        r=master(encoder,dom,edges,roots,couplings,known,remaining); item=dict(iteration=iteration,learned_edges=sorted(learned),result=r); trace.append(item)
        if 'assignment' not in r: status=r['status']; save(name+'_trace.json',trace); break
        values=r['assignment']; key=[None]*p
        for c in tr['live'][0]: key[values[classes[0,c]]]=c
        missing=iter(c for c in range(p) if c not in tr['live'][0])
        for i,c in enumerate(key):
            if c is None: key[i]=next(missing)
        decoded,_=A.decode(rows,key,param); physical=decoded is not None and all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l] for a,u,b,v,l in words)
        item.update(candidate_key=key,candidate_key_sha256=digest(key),physical_pass=physical)
        if physical:
            status='PHYSICAL_KEY'; save(name+'_trace.json',trace); encoder.close()
            return dict(**common,status=status,seconds=time.monotonic()-start,key=key,key_freeze_sha256=digest(key),decoded=decoded,iterations=len(trace),trace_sha256=digest(trace))
        failures=[]
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; head=values[classes[v,eye]]
            for c in tr['live'][w]:
                if c==eye: continue
                before,after=values[classes[v,c]],values[classes[w,c]]
                if before==head or after!=((head if before==(head+d)%p else before)+s)%p: assert w not in learned; failures.append(w); break
        assert failures; selected=sorted(failures,key=lambda w:(tr['depth'][w],tr['parent'][w][0],w))[:16]
        item.update(failing_edges=failures,selected_edges=selected); learned.update(selected); save(name+'_trace.json',trace)
        save(name+'_checkpoint.json',dict(iteration=iteration,learned_edges=sorted(learned),elapsed_seconds=time.monotonic()-start,state='AFTER_MASTER',**encoder.snapshot()))
        if p==83: print(name,'iteration',iteration,'native',r['native_seconds'],'core',r['core_variables'],'clauses',r['clauses'],'edges',len(learned),'elapsed',time.monotonic()-start,flush=True)
    encoder.close(); return dict(**common,status=status,seconds=time.monotonic()-start,iterations=len(trace),trace_sha256=digest(trace))

def source(rows):
    rng=random.Random(672000); key=rng.sample(range(83),83); tr=A.trie(rows); parent=list(range(len(tr['parent'])))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    classes=[root(v) for v in range(len(parent))]; adjacent={c:set() for c in classes[1:]}
    for children in tr['children']:
        cs=[classes[w] for w in children.values()]; assert len(cs)==len(set(cs))
        for c in cs: adjacent[c].update(set(cs)-{c})
    draws={}; chosen={}; assert max(map(len,adjacent.values()))<41
    for c in sorted(adjacent):
        draws[c]=rng.randrange(41); forbidden={chosen[q] for q in adjacent[c] if q in chosen}
        chosen[c]=next((draws[c]+j)%41 for j in range(41) if (draws[c]+j)%41 not in forbidden)
    inputs=[[chosen[classes[w]] for w in path] for path in tr['paths']]; generated=[]
    for ops in inputs:
        deck=key[:]; row=[]
        for h in ops:
            row.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]
        generated.append(row)
    assert A.trie(generated)['paths']==tr['paths'] and A.decode(generated,key,PARAM)[0]==inputs
    coverage=dict(full_eyes=len({c for row in generated for c in row}),train_eyes=len({c for p in TRAIN for c in generated[p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    return dict(seed=672000,key=key,inputs=inputs,rows=generated,draws=sorted(draws.items()),chosen=sorted(chosen.items()),coverage=coverage,
        source_sha256=digest(generated),input_sha256=digest(inputs),key_sha256=digest(key),full_topology_exposed=True)

def coupling_truth():
    out=[]
    for p,d,s,k in [(5,1,1,2),(7,2,1,3)]:
        for j,(h,b,a) in enumerate([(0,1,2),(0,0,1),(0,1,0),(0,1,1),(0,0,0),(1,0,2)]):
            domains=[(1<<p)-1]*(max(h,b,a)+1); domains[h]=(1<<k)-1
            encoder=CNF(domains,p,f'coupling{p}_{j}',1)
            for i in range(len(domains)): encoder.ensure(i)
            encoder.coupling(h,b,a,d,s); count=0; total=0
            for values in itertools.product(*[list(P.bits(mask)) for mask in domains]):
                expected=values[b]!=values[h] and values[a]==((values[h] if values[b]==(values[h]+d)%p else values[b])+s)%p
                status,_=encoder.solve(2,[encoder.lit(i,v) for i,v in enumerate(values)])
                assert status is expected,(p,h,b,a,values,status,expected); count+=expected; total+=1
            encoder.close(); out.append(dict(parameter=[p,d,s,k],identities=[h,b,a],assignments=total,valid_count=count))
    return out

def api_check():
    solver=pycryptosat.Solver(threads=16); solver.add_clause([1,2]); answers=[solver.solve()[0]]
    solver.add_clause([-1]); answers.append(solver.solve()[0]); solver.add_clause([-2]); answers.append(solver.solve()[0]); assert answers==[True,True,False]
    limit=pycryptosat.Solver(threads=16); n,m=20,19; variable=lambda i,j:1+i*m+j
    for i in range(n): limit.add_clause([variable(i,j) for j in range(m)])
    for j in range(m):
        for i in range(n):
            for k in range(i+1,n): limit.add_clause([-variable(i,j),-variable(k,j)])
    start=time.monotonic(); status,_=limit.solve(time_limit=.05); elapsed=time.monotonic()-start
    assert status is None and elapsed<5
    return dict(version=pycryptosat.__version__,threads=16,incremental_answers=answers,limited_status=status,limit_seconds=.05,elapsed_seconds=elapsed)

def preflight():
    api=api_check(); truth=coupling_truth(); rng=random.Random(672100); binary=[]
    for case in range(100):
        p=2+case%2; n=4+case%3; dom=[rng.randrange(1,1<<p) for _ in range(n)]; edges={}
        for a in range(n):
            for b in range(a+1,n):
                if case%5==0 or rng.random()<.5: edges[a,b]=[rng.randrange(1<<p) for _ in range(p)]
        count=0; roots=[0,1]
        for values in itertools.product(range(p),repeat=n):
            if values[0]!=values[1] and all(mask>>v&1 for mask,v in zip(dom,values)) and all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in edges.items()): count+=1
        encoder=CNF(dom,p,f'tiny_binary{case}',1); encoder.root_injective(roots); r=master(encoder,dom,edges,roots,[],None,10); encoder.close()
        assert ('assignment' in r)==bool(count) and r['status'] not in ('UNKNOWN','BUDGET_ENCODING')
        binary.append(dict(domains=dom,relations=[[a,b,m] for (a,b),m in sorted(edges.items())],roots=roots,alphabet=p,valid_count=count,result=r))
    saved=json.loads((ROOT/'experiments/naugam_word_transport/preflight.json').read_bytes())['cases']; physical=[]; candidates=admitted=0
    for j,case in enumerate(saved):
        rows,param,words=case['rows'],case['parameter'],case['words']; valid=[]
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops,_=A.decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words): valid.append(list(key))
        assert len(valid)==case['valid_key_count']; admitted+=len(valid)
        r=recovery(rows,param,words,f'tiny_physical{j}',valid[0] if valid else None,budget=10)
        assert ('key' in r)==bool(valid) and r['status'] not in ('UNKNOWN','BUDGET','ITERATION_CAP','BUDGET_ENCODING')
        physical.append(dict(rows=rows,parameter=param,words=words,valid_key_count=len(valid),result=r,trace=f'tiny_physical{j}_trace.json'))
    return dict(api=api,coupling_truth=truth,binary=binary,physical=physical,enumerated_physical_keys=candidates,valid_physical_keys=admitted)

def main():
    assert pycryptosat.__version__=='5.18.0'
    small=preflight(); save('preflight.json',small); print('CNF truth +100 binary +12 physical +API oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=source(rows); save('source.json',src); print('source coverage',src['coverage'],flush=True)
    admitted=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41
    control=target=None; gate=False
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        r=recovery([src['rows'][p] for p in TRAIN],PARAM,words,'control',src['key']); mapping=None
        if 'key' in r:
            forward={}; back={}; okay=True
            for p,ops in zip(TRAIN,r['decoded']):
                for a,b in zip(ops,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in back and back[b]!=a: okay=False
                    forward[a]=b; back[b]=a
            if okay: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; freeze=digest(pairs)
        decoded=A.decode(src['rows'],r['key'],PARAM)[0] if 'key' in r else None
        aligned=[[mapping.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        assert digest(pairs)==freeze; gate=aligned==[src['inputs'][p] for p in RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=freeze,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        save('control.json',control); print('control',r['status'],r['seconds'],'gate',gate,flush=True)
        if gate:
            r=recovery([rows[p] for p in TRAIN],PARAM,words,'target'); target=dict(result=r,full_decoded=A.decode(rows,r['key'],PARAM)[0] if 'key' in r else None,retrospective=True)
            save('target.json',target); print('target',r['status'],r['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',HELPER,ROOT/'experiments/naugam_transport_hall/run.py',ROOT/'experiments/naugam_word_transport/audit.py',ROOT/'experiments/naugam_trie_recovery/audit.py',HERE/'PLAN.md',Path(__file__),HERE/'run_v1.py',HERE/'abort_v1.json',HERE/'preflight.json',HERE/'source.json']
    paths+=sorted(HERE.glob('*_trace.json'))+sorted(HERE.glob('*_checkpoint.json'))+sorted(HERE.glob('*.cnf'))
    if control is not None: paths.append(HERE/'control.json')
    if target is not None: paths.append(HERE/'target.json')
    save('result.json',dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
