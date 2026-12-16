import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/naugam_trie_recovery/audit.py'
spec=importlib.util.spec_from_file_location('independent_folded_state',HELPER); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
TRAIN=A.TRAIN; RESERVE=A.RESERVE; WORDS=A.WORDS; PARAM=(83,33,8,41)

def links(rows,tr,words):
    result=set()
    for a,u,b,v,l in words:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); forward={}; backward={}
        for x,y in pairs:
            if forward.setdefault(x,y)!=y or backward.setdefault(y,x)!=x: return None
        for offset in range(1,l+1):
            t,q=u+offset,v+offset; left=tr['paths'][a][t-1] if t else 0; right=tr['paths'][b][q-1] if q else 0
            for x,y in sorted(set(pairs)):
                if x in tr['live'][left] and y in tr['live'][right] and (left,x)!=(right,y): result.add(tuple(sorted(((left,x),(right,y)))))
    return sorted(result)

def domains(rows,param,words):
    p,d,s,k=param; tr=A.trie(rows); rel=links(rows,tr,words)
    if rel is None: return tr,None,None,dict(status='WORD_MAP_CONFLICT')
    dom={(v,c):set(range(p)) for v,ls in enumerate(tr['live']) for c in ls}; changed=True; rounds=0
    while changed:
        changed=False; rounds+=1
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; t=tr['depth'][v]; active={(h-t*s)%p for h in range(k)}; target={(a+d)%p for a in active}
            for c in tr['live'][v]:
                if c!=eye and c not in tr['live'][w]: continue
                child=dom.get((w,c)); before=set(); after=set()
                for a in dom[v,c]:
                    options={(a+d)%p} if c==eye and a in active else set() if c==eye else {a}|({(a-d)%p} if a in target else set())
                    good=options if child is None else options&child
                    if good: before.add(a); after|=good
                if before!=dom[v,c]: dom[v,c]=before; changed=True
                if child is not None and child!=after: dom[w,c]=after; changed=True
        for (v,c),(w,e) in rel:
            delta=(tr['depth'][v]-tr['depth'][w])*s%p
            before={a for a in dom[v,c] if (a+delta)%p in dom[w,e]}; after={(a+delta)%p for a in before}
            if before!=dom[v,c]: dom[v,c]=before; changed=True
            if after!=dom[w,e]: dom[w,e]=after; changed=True
        if any(not a for a in dom.values()): break
    return tr,dom,rel,dict(status='CONSISTENT' if all(dom.values()) else 'EMPTY',rounds=rounds,
        slots_remaining=sum(map(len,dom.values())),domain_sha256=A.digest([[v,c,sorted(a)] for (v,c),a in sorted(dom.items())]))

def validate_key(rows,key,param,words,tr,dom,rel):
    decoded,known=A.decode(rows,key,param,True); assert decoded is not None; p,d,s,k=param
    for a,u,b,v,l in words: assert decoded[a][u+1:u+l]==decoded[b][v+1:v+l]
    for (v,c),(w,e) in rel: assert (known[v][c]+tr['depth'][v]*s)%p==(known[w][e]+tr['depth'][w]*s)%p
    assert all(known[v][c] in allowed for (v,c),allowed in dom.items())
    for row,ops in zip(rows,decoded):
        deck=key[:]; produced=[]
        for h in ops:
            produced.append(deck[h]); j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-s:]+deck[:-s] if s else deck
        assert produced==row
        for h in ops[::-1]:
            if s: deck=deck[s:]+deck[:s]
            j=(h+d)%p; deck[h],deck[j]=deck[j],deck[h]
        assert deck==key
    return decoded

def source_check(src,rows):
    assert src['seed']==667000; rng=random.Random(667000); key=rng.sample(range(83),83); target=A.trie(rows); n=len(target['parent']); graph={v:set() for v in range(1,n)}
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=target['paths'][a][u+j],target['paths'][b][v+j]; graph[x].add(y); graph[y].add(x)
    owner={}
    for v in range(1,n):
        if v in owner: continue
        found={v}; queue=[v]
        while queue:
            c=queue.pop()
            for d in graph[c]:
                if d not in found: found.add(d); queue.append(d)
        anchor=min(found)
        for c in found: owner[c]=anchor
    classes=sorted(set(owner.values())); adjacent={c:set() for c in classes}
    for children in target['children']:
        siblings=[owner[v] for v in children.values()]; assert len(siblings)==len(set(siblings))
        for c in siblings: adjacent[c]|=set(siblings)-{c}
    draws={}; chosen={}
    for c in classes:
        value=rng.randrange(41); draws[c]=value; excluded={chosen[d] for d in adjacent[c] if d in chosen}
        chosen[c]=next(h for h in list(range(value,41))+list(range(value)) if h not in excluded)
    expected=[[chosen[owner[v]] for v in path] for path in target['paths']]
    assert key==src['key'] and expected==src['inputs'] and [[c,v] for c,v in sorted(draws.items())]==src['draws'] and [[c,v] for c,v in sorted(chosen.items())]==src['chosen']
    coverage=A.source_check(src,rows)
    assert src['coverage']==dict(full_eyes=coverage['full_eye_coverage'],train_eyes=coverage['train_eye_coverage'],train_heads=coverage['train_input_coverage'])
    return coverage

def tiny():
    saved=json.loads((HERE/'preflight.json').read_bytes()); total=valid=0
    for c in saved['cases']:
        param=c['parameter']; tr,dom,rel,profile=domains(c['rows'],param,c['words']); count=0
        for key in itertools.permutations(range(param[0])):
            total+=1; decoded,_=A.decode(c['rows'],list(key),param)
            if decoded is None or not all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l] for a,u,b,v,l in c['words']): continue
            assert dom is not None and all(dom.values()); validate_key(c['rows'],list(key),param,c['words'],tr,dom,rel); count+=1
        assert count==c['valid_key_count']; valid+=count; r=c['result']; assert ('key' in r)==bool(count)
        if count:
            assert r['profile']['domain_sha256']==profile['domain_sha256']
            assert A.digest(r['key'])==r['key_freeze_sha256']; assert validate_key(c['rows'],r['key'],param,c['words'],tr,dom,rel)==r['decoded']
    assert total==saved['enumerated_keys']; return dict(tiny_cases=len(saved['cases']),enumerated_initial_keys=total,valid_keys_preserved=valid)

def check_fit(rows,r,words,precomputed=None):
    assert r['parameter']==list(PARAM) and r['words']==[list(w) for w in words] and r['input_sha256']==A.digest(rows)
    tr,dom,rel,profile=precomputed if precomputed else domains(rows,PARAM,words)
    if r['status'] in ('DOMAIN_EMPTY','WORD_MAP_CONFLICT','OCCUPANCY_COLLISION','TRANSPORT_DOMAIN_EMPTY'):
        assert dom is None or not all(dom.values()); return 0
    assert r['workers']==16 and r['seed']==667 and r['budget']==600 and r['hints']==0 and r['profile']['domain_sha256']==profile['domain_sha256']
    if 'key' not in r: assert r['status'] in ('UNKNOWN','INFEASIBLE'); return 0
    assert A.digest(r['key'])==r['key_freeze_sha256']; assert validate_key(rows,r['key'],PARAM,words,tr,dom,rel)==r['decoded']
    return sum(map(len,rows))

def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=json.loads((HERE/'source.json').read_bytes()); coverage=source_check(src,rows); admitted=coverage['full_eye_coverage']==83 and coverage['train_eye_coverage']>=82 and coverage['train_input_coverage']==41
    if '--source-only' in sys.argv:
        train=[src['rows'][p] for p in TRAIN]; tr=A.trie(train); local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        rel=links(train,tr,words); decoded,known=A.decode(train,src['key'],PARAM,True)
        assert all((known[v][c]+tr['depth'][v]*8)%83==(known[w][e]+tr['depth'][w]*8)%83 for (v,c),(w,e) in rel)
        print(json.dumps(dict(status='PASS',coverage=coverage,known_source_transport_relations=len(rel)))); return
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    small=tiny(); assert admitted==receipt['coverage_admitted']; control=target=None; fitted=0; gate=False; profile=None
    if admitted:
        local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]; train=[src['rows'][p] for p in TRAIN]
        pre=domains(train,PARAM,words); profile=pre[3]; validate_key(train,src['key'],PARAM,words,*pre[:3]); control=json.loads((HERE/'control.json').read_bytes()); r=control['result']
        fitted+=check_fit(train,r,words,pre); assert r['status'] not in ('INFEASIBLE','DOMAIN_EMPTY','WORD_MAP_CONFLICT','OCCUPANCY_COLLISION','TRANSPORT_DOMAIN_EMPTY')
        pairs=None
        if 'key' in r:
            forward={}; inverse={}; valid=True
            for p,rr in zip(TRAIN,r['decoded']):
                for a,b in zip(rr,src['inputs'][p]):
                    if a in forward and forward[a]!=b or b in inverse and inverse[b]!=a: valid=False
                    forward[a]=b; inverse[b]=a
            if valid: pairs=sorted(forward.items())
        assert (None if pairs is None else [list(x) for x in pairs])==control['alignment'] and A.digest(pairs)==control['alignment_freeze_sha256']
        decoded,_=A.decode(src['rows'],r['key'],PARAM) if 'key' in r else (None,None); assert decoded==control['full_decoded']
        mapping=dict(pairs) if pairs is not None else None; aligned=[[mapping.get(v) for v in decoded[p]] for p in RESERVE] if decoded is not None and mapping is not None else None
        assert aligned==control['aligned_reserve']; gate=aligned==[src['inputs'][p] for p in RESERVE]; assert gate==control['gate_pass']
        if gate:
            target=json.loads((HERE/'target.json').read_bytes()); fitted+=check_fit([rows[p] for p in TRAIN],target['result'],words)
            decoded,_=A.decode(rows,target['result']['key'],PARAM) if 'key' in target['result'] else (None,None)
            assert decoded==target['full_decoded'] and target['retrospective']
    assert gate==receipt['gate_pass']==receipt['target_admitted']
    out=dict(status='PASS',**small,coverage=coverage,known_source_domain_profile=profile,fitted_training_cells=fitted,
             control_status=control['result']['status'] if control else None,prediction_gate=gate,target_status=target['result']['status'] if target else None,
             native_large_infeasibility_independently_proved=False,no_plaintext_claim=True,
             receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             independent_helper_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
