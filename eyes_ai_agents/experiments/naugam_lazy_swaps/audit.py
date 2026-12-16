import hashlib
import importlib.util
import itertools
import json
import random
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
CHECK=ROOT/'experiments/naugam_transport_hall/audit.py'
spec=importlib.util.spec_from_file_location('independent_quotient',CHECK)
C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
A=C.A; TRAIN=A.TRAIN; RESERVE=A.RESERVE; WORDS=A.WORDS; PARAM=(83,33,8,41); digest=A.digest

def decode(rows,key,param):
    p,d,s,k=param; assert sorted(key)==list(range(p)); out=[]
    for row in rows:
        deck=key[:]; heads=[]
        for card in row:
            h=deck.index(card)
            if h>=k: return None
            heads.append(h); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[(p-s)%p:]+deck[:(p-s)%p]
        out.append(heads)
    return out

def known_positions(rows,key,param,tr,groups):
    p,d,s,k=param; known={}
    for row,path in zip(rows,tr['paths']):
        deck=key[:]; node=0
        for card,w in zip(row,path):
            for c in tr['live'][node]:
                i=groups[node,c]; position=deck.index(c); assert known.setdefault(i,position)==position
            h=deck.index(card); assert h<k; j=(h+d)%p
            deck[h],deck[j]=deck[j],deck[h]; deck=deck[(p-s)%p:]+deck[:(p-s)%p]; node=w
    return known

def prefix_lengths(rows,key,param):
    p,d,s,k=param; lengths=[]
    for row in rows:
        deck=key[:]; count=0
        for card in row:
            h=deck.index(card)
            if h>=k: break
            count+=1; j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
            deck=deck[(p-s)%p:]+deck[:(p-s)%p]
        lengths.append(count)
    return lengths

def regenerate(src,rows):
    tr=A.trie(rows); graph={v:set() for v in range(1,len(tr['parent']))}
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=tr['paths'][a][u+j],tr['paths'][b][v+j]; graph[x].add(y); graph[y].add(x)
    owner={}
    for v in sorted(graph):
        if v in owner: continue
        found={v}; stack=[v]
        while stack:
            for w in graph[stack.pop()]:
                if w not in found: found.add(w); stack.append(w)
        for w in found: owner[w]=min(found)
    adjacent={c:set() for c in owner.values()}
    for children in tr['children']:
        classes=[owner[w] for w in children.values()]; assert len(set(classes))==len(classes)
        for c in classes: adjacent[c]|=set(classes)-{c}
    rng=random.Random(671000); key=rng.sample(range(83),83); draws={}; chosen={}
    for c in sorted(adjacent):
        draws[c]=rng.randrange(41); forbidden={chosen[w] for w in adjacent[c] if w in chosen}
        chosen[c]=next(h for h in list(range(draws[c],41))+list(range(draws[c])) if h not in forbidden)
    inputs=[[chosen[owner[w]] for w in path] for path in tr['paths']]
    assert src['seed']==671000 and src['key']==key and src['inputs']==inputs
    assert src['draws']==[list(q) for q in sorted(draws.items())] and src['chosen']==[list(q) for q in sorted(chosen.items())]
    assert src['key_sha256']==digest(key) and src['input_sha256']==digest(inputs) and src['source_sha256']==digest(src['rows'])
    assert decode(src['rows'],key,PARAM)==inputs and A.trie(src['rows'])['paths']==tr['paths']
    coverage=dict(full_eyes=len({c for row in src['rows'] for c in row}),train_eyes=len({c for p in TRAIN for c in src['rows'][p]}),train_heads=len({h for p in TRAIN for h in inputs[p]}))
    assert src['coverage']==coverage; return coverage

def validate_assignment(dom,packed,r):
    if 'assignment' not in r: return None
    values=r['assignment']; assert len(values)==len(dom) and digest(values)==r['assignment_sha256']
    assert all(0<=v<mask.bit_length() and mask>>v&1 for mask,v in zip(dom,values))
    assert all(matrix[values[a]]>>values[b]&1 for a,b,matrix,_ in packed)
    return values

def check_trace(rows,param,words,name,summary,key=None):
    p,d,s,k=param; tr,groups,dom,cliques,packed=C.reconstruct(rows,param,words)
    known=known_positions(rows,key,param,tr,groups) if key is not None else None
    if known is not None:
        assert all(mask>>known[i]&1 for i,mask in enumerate(dom))
        assert all(matrix[known[a]]>>known[b]&1 for a,b,matrix,_ in packed)
    trace=json.loads((HERE/(name+'_trace.json')).read_bytes()); assert len(trace)==summary['iterations'] and digest(trace)==summary['trace_sha256']
    learned=set(); cut_count=0; checked_models=0; native_phases=[]; prefix_diagnostics=[]
    for iteration,item in enumerate(trace):
        assert item['iteration']==iteration and item['learned_edges']==sorted(learned); r=item['result']
        couplings=[]
        for w in sorted(learned):
            v,eye=tr['parent'][w]
            for c in sorted(tr['live'][w]):
                if c!=eye: couplings.append((groups[v,eye],groups[v,c],groups[w,c]))
        assert len(couplings)==r['learned_couplings'] and r['hints']==0
        if known is not None:
            for h,b,a in couplings:
                assert known[b]!=known[h] and known[a]==((known[h] if known[b]==(known[h]+d)%p else known[b])+s)%p
                cut_count+=1
        if 'log_sha256' in r:
            log=(HERE/f'{name}_{iteration:02}.log').read_bytes(); assert hashlib.sha256(log).hexdigest()==r['log_sha256']
            phase=re.search(rb'Starting search at ([0-9.]+)s with ([0-9]+) workers',log)
            assert r['workers']==(16 if p==83 else 1) and r['seed']==671
            assert r['search_start_seconds']==(float(phase[1]) if phase else None)
            native_phases.append(dict(iteration=iteration,status=r['status'],search_start=r['search_start_seconds'],native_seconds=r['native_seconds'],branches=r['branches'],conflicts=r['conflicts']))
        values=validate_assignment(dom,packed,r)
        if values is None:
            assert iteration==len(trace)-1 and summary['status']==r['status']; break
        checked_models+=1; root=[groups[0,c] for c in sorted(tr['live'][0])]; assert len({values[i] for i in root})==len(root)
        for h,b,a in couplings: assert values[b]!=values[h] and values[a]==((values[h] if values[b]==(values[h]+d)%p else values[b])+s)%p
        candidate=[None]*p
        for c in tr['live'][0]: candidate[values[groups[0,c]]]=c
        unused=iter(c for c in range(p) if c not in tr['live'][0])
        for i,c in enumerate(candidate):
            if c is None: candidate[i]=next(unused)
        assert item['candidate_key']==candidate and digest(candidate)==item['candidate_key_sha256']
        prefix_diagnostics.append(dict(iteration=iteration,literal_training_prefix_lengths=prefix_lengths(rows,candidate,param)))
        ops=decode(rows,candidate,param); physical=ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words)
        assert item['physical_pass']==physical
        if physical:
            assert iteration==len(trace)-1 and summary['status']=='PHYSICAL_KEY' and summary['key']==candidate and summary['decoded']==ops
            assert summary['key_freeze_sha256']==digest(candidate); break
        failing=[]
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; h=values[groups[v,eye]]
            if any(c!=eye and (values[groups[v,c]]==h or values[groups[w,c]]!=((h if values[groups[v,c]]==(h+d)%p else values[groups[v,c]])+s)%p) for c in tr['live'][w]): failing.append(w)
        assert item['failing_edges']==failing and not(set(failing)&learned)
        selected=sorted(failing,key=lambda w:(tr['depth'][w],tr['parent'][w][0],w))[:16]
        assert selected==item['selected_edges']; learned.update(selected)
    assert summary['input_sha256']==digest(rows) and summary['parameter']==list(param) and summary['words']==[list(w) for w in words]
    return dict(iterations=len(trace),checked_SAT_models=checked_models,known_key_cut_checks=cut_count,final_learned_edges=len(learned),native_phases=native_phases,
        posthoc_training_replay_diagnostics=prefix_diagnostics)

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    small=json.loads((HERE/'preflight.json').read_bytes()); assignments=0
    for case in small['binary']:
        dom=case['domains']; packed=[(a,b,m,None) for a,b,m in case['relations']]; count=0
        for values in itertools.product(range(case['alphabet']),repeat=len(dom)):
            assignments+=1
            if len({values[i] for i in case['roots']})==len(case['roots']) and all(mask>>v&1 for mask,v in zip(dom,values)) and all(m[values[a]]>>values[b]&1 for a,b,m,_ in packed): count+=1
        assert count==case['valid_count'] and ('assignment' in case['result'])==bool(count)
        values=validate_assignment(dom,packed,case['result'])
        if values is not None: assert len({values[i] for i in case['roots']})==len(case['roots'])
    candidates=valid=0
    for j,case in enumerate(small['physical']):
        rows,param,words=case['rows'],case['parameter'],case['words']; keys=[]
        for key in itertools.permutations(range(param[0])):
            candidates+=1; ops=decode(rows,list(key),param)
            if ops is not None and all(ops[a][u+1:u+l]==ops[b][v+1:v+l] for a,u,b,v,l in words): keys.append(list(key))
        assert len(keys)==case['valid_key_count'] and ('key' in case['result'])==bool(keys)
        for key in keys: check_trace(rows,param,words,f'tiny_physical{j}',case['result'],key)
        if not keys: check_trace(rows,param,words,f'tiny_physical{j}',case['result'])
        valid+=len(keys)
    assert candidates==small['enumerated_physical_keys']==30960 and valid==small['valid_physical_keys']==15
    print('independent tiny oracles PASS',flush=True)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=json.loads((HERE/'source.json').read_bytes()); coverage=regenerate(src,rows)
    admitted=coverage['full_eyes']==83 and coverage['train_eyes']>=82 and coverage['train_heads']==41; assert receipt['coverage_admitted']==admitted
    gate=False; control_audit=None
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        control=json.loads((HERE/'control.json').read_bytes()); r=control['result']
        control_audit=check_trace([src['rows'][p] for p in TRAIN],PARAM,words,'control',r,src['key'])
        mapping=None
        if 'key' in r:
            forward={}; backward={}; okay=True
            for p,ops in zip(TRAIN,r['decoded']):
                for a,b in zip(ops,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in backward and backward[b]!=a: okay=False
                    forward[a]=b; backward[b]=a
            if okay: mapping=forward
        pairs=sorted(mapping.items()) if mapping is not None else None
        assert control['alignment']==([list(pair) for pair in pairs] if pairs is not None else None) and control['alignment_freeze_sha256']==digest(pairs)
        decoded=decode(src['rows'],r['key'],PARAM) if 'key' in r else None
        aligned=[[mapping.get(h) for h in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        gate=aligned==[src['inputs'][p] for p in RESERVE]
        assert control['full_decoded']==decoded and control['aligned_reserve']==aligned and control['gate_pass']==gate
        if gate:
            target=json.loads((HERE/'target.json').read_bytes()); rr=target['result']; check_trace([rows[p] for p in TRAIN],PARAM,words,'target',rr)
            assert target['full_decoded']==(decode(rows,rr['key'],PARAM) if 'key' in rr else None)
    assert receipt['gate_pass']==gate and receipt['target_admitted']==gate and (HERE/'target.json').exists()==gate
    out=dict(status='PASS',tiny_binary_cases=len(small['binary']),tiny_binary_assignments=assignments,tiny_physical_cases=len(small['physical']),
        exhaustive_physical_keys=candidates,valid_keys_preserved=valid,coverage=coverage,control=control_audit,gate_pass=gate,target_admitted=gate,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),independent_builder_sha256=hashlib.sha256(CHECK.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
