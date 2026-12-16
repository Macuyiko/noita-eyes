import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/naugam_incremental_cnf/audit.py'
spec=importlib.util.spec_from_file_location('independent_physics',HELPER)
D=importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
A=D.A; C=D.C; digest=A.digest; WORDS=A.WORDS; PARAM=(83,33,8,41); TRAIN=A.TRAIN; RESERVE=A.RESERVE

def regenerate(src,rows):
    tr=A.trie(rows); graph={v:set() for v in range(1,len(tr['parent']))}
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=tr['paths'][a][u+j],tr['paths'][b][v+j]; graph[x].add(y); graph[y].add(x)
    owner={}
    for v in sorted(graph):
        if v in owner: continue
        stack=[v]; found={v}
        while stack:
            for w in graph[stack.pop()]:
                if w not in found: found.add(w); stack.append(w)
        for w in found: owner[w]=min(found)
    neighbors={c:set() for c in owner.values()}
    for children in tr['children']:
        cs=[owner[w] for w in children.values()]; assert len(cs)==len(set(cs))
        for c in cs: neighbors[c]|=set(cs)-{c}
    rng=random.Random(673000); key=rng.sample(range(83),83); draws={}; chosen={}
    for c in sorted(neighbors):
        draws[c]=rng.randrange(41); forbidden={chosen[w] for w in neighbors[c] if w in chosen}
        chosen[c]=next(h for h in list(range(draws[c],41))+list(range(draws[c])) if h not in forbidden)
    inputs=[[chosen[owner[w]] for w in path] for path in tr['paths']]
    assert src['seed']==673000 and src['key']==key and src['inputs']==inputs
    assert src['draws']==[list(q) for q in sorted(draws.items())] and src['chosen']==[list(q) for q in sorted(chosen.items())]
    assert src['key_sha256']==digest(key) and src['input_sha256']==digest(inputs) and src['source_sha256']==digest(src['rows'])
    assert D.decode(src['rows'],key,PARAM)==inputs and A.trie(src['rows'])['paths']==tr['paths']
    coverage=dict(full_eyes=len({c for row in src['rows'] for c in row}),train_eyes=len({c for p in TRAIN for c in src['rows'][p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    assert coverage==src['coverage']; return coverage

def check_cnf(name,rows,param,words,key,result):
    start=time.monotonic(); tr,groups,dom,cliques,packed=C.reconstruct(rows,param,words)
    known=D.known_positions(rows,key,param,tr,groups); schema=json.loads((HERE/(name+'_schema.json')).read_bytes())
    truth=bytearray(schema['boolean_variables']+1); covered=bytearray(len(truth)); p,d,s,k=param
    def assign(literal,value):
        assert 0<literal<len(truth)
        if covered[literal]: assert truth[literal]==value
        truth[literal]=value; covered[literal]=1
    for text,encoded in schema['primary'].items():
        i=int(text); assert {position for position,literal in encoded}=={a for a in range(p) if dom[i]>>a&1}
        for position,literal in encoded: assign(literal,position==known[i])
    for literals,auxiliary in schema['amo']:
        assert all(covered[lit] for lit in literals) and sum(truth[lit] for lit in literals)<=1
        assert len(auxiliary)==(len(literals)-1 if len(literals)>=3 else 0)
        prefix=False
        for i,literal in enumerate(auxiliary): prefix=prefix or bool(truth[literals[i]]); assign(literal,prefix)
    for h,b,a,dd,ss,literal in schema['touch']:
        assert dd==d and ss==s and known[b]!=known[h]
        touch=known[b]==(known[h]+d)%p; assert known[a]==((known[h] if touch else known[b])+s)%p
        assign(literal,touch)
    assert all(covered[1:]); count=0; model_hash=hashlib.sha256()
    with (HERE/(name+'.cnf')).open('rb') as handle:
        for line in handle:
            model_hash.update(line); clause=list(map(int,line.split())); assert clause[-1]==0
            assert all(0<abs(lit)<len(truth) for lit in clause[:-1])
            assert any(bool(truth[abs(lit)])==(lit>0) for lit in clause[:-1]),('false source clause',name,count)
            count+=1
        length=handle.tell()
    native=result['master']; assert model_hash.hexdigest()==native['model_sha256']
    assert count==schema['clauses']==native['clauses'] and length==native['cnf_bytes']
    assert len(truth)-1==native['boolean_variables'] and schema['p']==p
    return dict(clauses_checked=count,boolean_variables=len(truth)-1,model_sha256=model_hash.hexdigest(),
        known_extension_sha256=hashlib.sha256(truth).hexdigest(),seconds=time.monotonic()-start)

def check_result(rows,param,words,result,name,key=None):
    assert result['input_sha256']==digest(rows) and result['parameter']==list(param) and result['words']==[list(w) for w in words]
    if 'master' not in result: return None
    r=result['master']; assert r['hints']==0 and result['hints']==0
    assert result['workers']==(16 if param[0]==83 else 1) and result['solver_version']=='5.18.0' and result['seed_override'] is None
    if 'assignment' in r:
        tr,groups,dom,cliques,packed=C.reconstruct(rows,param,words); values=D.validate_assignment(dom,packed,r)
        p,d,s,k=param
        for v,live in enumerate(tr['live']): assert len({values[groups[v,c]] for c in live})==len(live)
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; head=values[groups[v,eye]]; assert head<k
            for c in tr['live'][w]:
                before=values[groups[v,c]]; after=values[groups[w,c]]
                expected=((head+d if c==eye else head if before==(head+d)%p else before)+s)%p
                assert after==expected
        assert result['status']=='PHYSICAL_KEY' and digest(result['key'])==result['key_freeze_sha256']
        ops=D.decode(rows,result['key'],param); assert ops is not None and ops==result['decoded']
        for a,u,b,v,l in words: assert ops[a][u+1:u+l]==ops[b][v+1:v+l]
    if key is not None: return check_cnf(name,rows,param,words,key,result)
    return None

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    prior=json.loads((ROOT/'experiments/naugam_incremental_cnf/audit.json').read_bytes())
    assert prior['status']=='PASS' and prior['tiny_binary_cases']==100 and prior['coupling_truth']['assignments']==492
    assert prior['audit_sha256']==hashlib.sha256(HELPER.read_bytes()).hexdigest()
    saved=json.loads((HERE/'preflight.json').read_bytes()); candidates=valid=clauses=0
    for j,case in enumerate(saved['cases']):
        rows,param,words=case['rows'],case['parameter'],case['words']; keys=[]
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops=D.decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words): keys.append(list(key))
        assert len(keys)==case['valid_keys'] and ('key' in case['result'])==bool(keys)
        for key in keys:
            checked=check_result(rows,param,words,case['result'],f'tiny{j}',key); clauses+=checked['clauses_checked']
        if not keys: check_result(rows,param,words,case['result'],f'tiny{j}')
        valid+=len(keys)
    assert candidates==saved['enumerated_keys']==30960 and valid==saved['valid_keys']==15
    print('tiny exact eager/key-extension checks PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=json.loads((HERE/'source.json').read_bytes()); coverage=regenerate(src,rows)
    admitted=coverage['full_eyes']==83 and coverage['train_eyes']>=82 and coverage['train_heads']==41; assert receipt['coverage_admitted']==admitted
    gate=False; control_audit=None
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        control=json.loads((HERE/'control.json').read_bytes()); r=control['result']; control_audit=check_result([src['rows'][p] for p in TRAIN],PARAM,words,r,'control',src['key'])
        forward=None
        if 'key' in r:
            mapping={}; inverse={}; okay=True
            for p,ops in zip(TRAIN,r['decoded']):
                for a,b in zip(ops,src['inputs'][p]):
                    if a in mapping and mapping[a]!=b or b in inverse and inverse[b]!=a: okay=False
                    mapping[a]=b; inverse[b]=a
            if okay: forward=mapping
        pairs=sorted(forward.items()) if forward is not None else None
        assert control['alignment']==([list(q) for q in pairs] if pairs is not None else None) and control['alignment_freeze_sha256']==digest(pairs)
        decoded=D.decode(src['rows'],r['key'],PARAM) if 'key' in r else None
        aligned=[[forward.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and forward is not None else None
        gate=aligned==[src['inputs'][p] for p in RESERVE]
        assert control['full_decoded']==decoded and control['aligned_reserve']==aligned and control['gate_pass']==gate
        if gate:
            target=json.loads((HERE/'target.json').read_bytes()); rr=target['result']; check_result([rows[p] for p in TRAIN],PARAM,words,rr,'target')
            assert target['full_decoded']==(D.decode(rows,rr['key'],PARAM) if 'key' in rr else None)
    assert receipt['gate_pass']==gate and receipt['target_admitted']==gate and (HERE/'target.json').exists()==gate
    out=dict(status='PASS',tiny_cases=len(saved['cases']),exhaustive_keys=candidates,valid_keys_preserved=valid,tiny_extension_clauses=clauses,
        reused_prior_binary_cases=100,reused_prior_coupling_assignments=492,coverage=coverage,control=control_audit,gate_pass=gate,target_admitted=gate,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
