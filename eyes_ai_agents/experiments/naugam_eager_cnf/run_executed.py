import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
ENCODER=ROOT/'experiments/naugam_incremental_cnf/run.py'
spec=importlib.util.spec_from_file_location('frozen_direct_cnf',ENCODER)
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
A=B.A; P=B.P; R=B.R; digest=A.digest; PARAM=B.PARAM; WORDS=B.WORDS; TRAIN=B.TRAIN; RESERVE=B.RESERVE

def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

class RecordedCNF(B.CNF):
    def __init__(self,domains,p,name,threads):
        self.amo_groups=[]; self.touch_groups=[]; self.schema_path=HERE/(name+'_schema.json')
        super().__init__(domains,p,str(HERE/name),threads)
    def amo(self,lits):
        before=self.variables; super().amo(lits)
        if len(lits)>1: self.amo_groups.append([list(lits),list(range(before+1,self.variables+1))])
    def coupling(self,h,b,a,d,s):
        key=(h,b,a,d,s)
        if key in self.couplings: return
        assert all(i in self.integer for i in [h,b,a]); before=self.variables
        super().coupling(h,b,a,d,s); assert self.variables==before+1
        self.touch_groups.append([h,b,a,d,s,self.variables])
    def solve(self,seconds,assumptions=None):
        self.file.flush(); self.schema_path.write_text(json.dumps(dict(primary={str(i):list(vs.items()) for i,vs in self.integer.items()},
            amo=self.amo_groups,touch=self.touch_groups,boolean_variables=self.variables,clauses=self.clauses,p=self.p),separators=(',',':'))+'\n')
        return super().solve(seconds,assumptions)

def fit(rows,param,words,name,key_check=None,budget=600):
    start=time.monotonic(); built,profile=R.setup(rows,param,words,key_check)
    common=dict(input_sha256=digest(rows),parameter=param,words=words,budget=budget,workers=16 if param[0]==83 else 1,
        profile=profile,solver_engine='CryptoMiniSat',solver_version=B.pycryptosat.__version__,seed_override=None,hints=0)
    if built is None: return dict(**common,status=profile['status'],seconds=time.monotonic()-start)
    tr,classes,dom,edges,roots,known=built; p,d,s,k=param; couplings=[]
    for w in range(1,len(tr['parent'])):
        v,eye=tr['parent'][w]
        for c in sorted(tr['live'][w]):
            if c!=eye: couplings.append((classes[v,eye],classes[v,c],classes[w,c],d,s))
    if known is not None:
        for h,b,a,d,s in couplings: assert known[b]!=known[h] and known[a]==((known[h] if known[b]==(known[h]+d)%p else known[b])+s)%p
    save(name+'_checkpoint.json',dict(stage='BEFORE_ENCODING',couplings=len(couplings),input_sha256=digest(rows),elapsed=time.monotonic()-start))
    encoder=RecordedCNF(dom,p,name,common['workers']); encoder.root_injective(roots)
    result=B.master(encoder,dom,edges,roots,couplings,known,budget-(time.monotonic()-start)); encoder.close()
    out=dict(**common,master=result,seconds=time.monotonic()-start,status=result['status'])
    if 'assignment' in result:
        values=result['assignment']; key=[None]*p
        for c in tr['live'][0]: key[values[classes[0,c]]]=c
        missing=iter(c for c in range(p) if c not in tr['live'][0])
        for i,c in enumerate(key):
            if c is None: key[i]=next(missing)
        decoded,_=A.decode(rows,key,param)
        assert decoded is not None and all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l] for a,u,b,v,l in words)
        out.update(status='PHYSICAL_KEY',key=key,key_freeze_sha256=digest(key),decoded=decoded)
    save(name+'_checkpoint.json',dict(stage='TERMINAL',status=out['status'],seconds=out['seconds']))
    return out

def source(rows):
    rng=random.Random(673000); key=rng.sample(range(83),83); tr=A.trie(rows); parent=list(range(len(tr['parent'])))
    def root(v):
        while parent[v]!=v: parent[v]=parent[parent[v]]; v=parent[v]
        return v
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=root(tr['paths'][a][u+j]),root(tr['paths'][b][v+j]); parent[max(x,y)]=min(x,y)
    classes=[root(v) for v in range(len(parent))]; neighbors={c:set() for c in classes[1:]}
    for children in tr['children']:
        cs=[classes[w] for w in children.values()]; assert len(cs)==len(set(cs))
        for c in cs: neighbors[c].update(set(cs)-{c})
    draws={}; chosen={}; assert max(map(len,neighbors.values()))<41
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
    return dict(seed=673000,key=key,inputs=inputs,rows=generated,draws=sorted(draws.items()),chosen=sorted(chosen.items()),coverage=coverage,
        source_sha256=digest(generated),input_sha256=digest(inputs),key_sha256=digest(key),full_topology_exposed=True)

def preflight():
    cases=json.loads((ROOT/'experiments/naugam_word_transport/preflight.json').read_bytes())['cases']; out=[]; count=valid=0
    for j,case in enumerate(cases):
        rows,param,words=case['rows'],case['parameter'],case['words']; keys=[]
        for key in itertools.permutations(range(param[0])):
            count+=1; ops,_=A.decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words): keys.append(list(key))
        assert len(keys)==case['valid_key_count']; valid+=len(keys)
        result=fit(rows,param,words,f'tiny{j}',keys[0] if keys else None,budget=10)
        assert ('key' in result)==bool(keys) and result['status'] not in ['UNKNOWN','BUDGET_ENCODING']
        out.append(dict(rows=rows,parameter=param,words=words,valid_keys=len(keys),result=result))
    return dict(cases=out,enumerated_keys=count,valid_keys=valid)

def main():
    assert B.pycryptosat.__version__=='5.18.0'
    small=preflight(); save('preflight.json',small); print('12 eager physical oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=source(rows); save('source.json',src); print('coverage',src['coverage'],flush=True)
    admitted=src['coverage']['full_eyes']==83 and src['coverage']['train_eyes']>=82 and src['coverage']['train_heads']==41
    control=target=None; gate=False
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        r=fit([src['rows'][p] for p in TRAIN],PARAM,words,'control',src['key']); mapping=None
        if 'key' in r:
            forward={}; backward={}; okay=True
            for p,ops in zip(TRAIN,r['decoded']):
                for a,b in zip(ops,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in backward and backward[b]!=a: okay=False
                    forward[a]=b; backward[b]=a
            if okay: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None; freeze=digest(pairs)
        decoded=A.decode(src['rows'],r['key'],PARAM)[0] if 'key' in r else None
        aligned=[[mapping.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        assert digest(pairs)==freeze; gate=aligned==[src['inputs'][p] for p in RESERVE]
        control=dict(result=r,alignment=pairs,alignment_freeze_sha256=freeze,full_decoded=decoded,aligned_reserve=aligned,gate_pass=gate)
        save('control.json',control); print('control',r['status'],r['seconds'],'gate',gate,flush=True)
        if gate:
            r=fit([rows[p] for p in TRAIN],PARAM,words,'target'); target=dict(result=r,full_decoded=A.decode(rows,r['key'],PARAM)[0] if 'key' in r else None,retrospective=True)
            save('target.json',target); print('target',r['status'],r['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',ENCODER,R.HELPER,ROOT/'experiments/naugam_transport_hall/run.py',ROOT/'experiments/naugam_word_transport/audit.py',ROOT/'experiments/naugam_trie_recovery/audit.py',
        ROOT/'experiments/naugam_incremental_cnf/preflight.json',ROOT/'experiments/naugam_incremental_cnf/audit.py',ROOT/'experiments/naugam_incremental_cnf/audit.json',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json']
    paths+=sorted(HERE.glob('*.cnf'))+sorted(HERE.glob('*_schema.json'))+sorted(HERE.glob('*_checkpoint.json'))
    if control is not None: paths.append(HERE/'control.json')
    if target is not None: paths.append(HERE/'target.json')
    save('result.json',dict(coverage_admitted=admitted,gate_pass=gate,target_admitted=target is not None,
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
