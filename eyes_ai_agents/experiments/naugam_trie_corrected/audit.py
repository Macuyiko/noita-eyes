import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/naugam_trie_recovery/audit.py'
spec=importlib.util.spec_from_file_location('independent_folded_physics',HELPER); A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
TRAIN=A.TRAIN; RESERVE=A.RESERVE; WORDS=A.WORDS; PARAM=(83,33,8,41)

def regenerate(src,rows):
    rng=random.Random(666000); key=rng.sample(range(83),83); tr=A.trie(rows); vertices=range(1,len(tr['parent'])); graph={v:set() for v in vertices}
    for a,u,b,v,l in WORDS:
        for j in range(1,l):
            x,y=tr['paths'][a][u+j],tr['paths'][b][v+j]; graph[x].add(y); graph[y].add(x)
    owner={}; classes=[]
    for v in vertices:
        if v in owner: continue
        group={v}; todo=[v]
        while todo:
            w=todo.pop()
            for z in graph[w]:
                if z not in group: group.add(z); todo.append(z)
        anchor=min(group); classes.append(anchor)
        for w in group: owner[w]=anchor
    neighbors={v:set() for v in classes}
    for children in tr['children']:
        groups=[owner[v] for v in children.values()]; assert len(set(groups))==len(groups)
        for v in groups: neighbors[v]|=set(groups)-{v}
    chosen={}; draws={}
    for v in sorted(classes):
        draw=rng.randrange(41); draws[v]=draw; excluded={chosen[w] for w in neighbors[v] if w in chosen}
        sequence=list(range(draw,41))+list(range(draw)); chosen[v]=next(h for h in sequence if h not in excluded)
    inputs=[[chosen[owner[v]] for v in path] for path in tr['paths']]
    assert key==src['key'] and inputs==src['inputs'] and src['seed']==666000
    assert [[v,h] for v,h in sorted(draws.items())]==src['draws'] and [[v,h] for v,h in sorted(chosen.items())]==src['chosen']
    assert src['classes']==len(classes) and src['graph_max_degree']==max(map(len,neighbors.values()))<41 and src['no_native_generation']
    return A.source_check(src,rows)

def physical(rows,key,decoded):
    assert sorted(key)==list(range(83)); count=0
    for row,ops in zip(rows,decoded):
        deck=key[:]; output=[]
        for h in ops:
            assert 0<=h<41; output.append(deck[h]); j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]; count+=1
        assert output==row
        for h in ops[::-1]:
            deck=deck[8:]+deck[:8]; j=(h+33)%83; deck[h],deck[j]=deck[j],deck[h]
        assert deck==key
    return count

def check_fit(rows,r,words):
    assert r['input_sha256']==A.digest(rows) and r['parameter']==list(PARAM) and r['words']==[list(w) for w in words]
    if r['status']=='DOMAIN_EMPTY': return 0
    assert r['workers']==16 and r['seed']==665 and r['budget']==600 and r['hints']==0
    if 'key' not in r:
        assert r['status'] in ('UNKNOWN','INFEASIBLE'); return 0
    assert r['status'] in ('OPTIMAL','FEASIBLE') and A.digest(r['key'])==r['key_freeze_sha256']
    decoded,_=A.decode(rows,r['key'],PARAM); assert decoded==r['decoded']
    for a,u,b,v,l in words: assert decoded[a][u+1:u+l]==decoded[b][v+1:v+l]
    return physical(rows,r['key'],decoded)

def alignment(decoded,truth):
    forward={}; back={}
    for rr,ss in zip(decoded,truth):
        for a,b in zip(rr,ss):
            if a in forward and forward[a]!=b or b in back and back[b]!=a: return None
            forward[a]=b; back[b]=a
    return sorted(forward.items())

def main():
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.NAMES]; assert sum(map(len,raw))==1036; rows=[r[1:] for r in raw]
    src=json.loads((HERE/'source.json').read_bytes()); coverage=regenerate(src,rows)
    expected=dict(full_eyes=coverage['full_eye_coverage'],train_eyes=coverage['train_eye_coverage'],train_heads=coverage['train_input_coverage'])
    assert expected==src['coverage']; admitted=expected['full_eyes']==83 and expected['train_eyes']>=82 and expected['train_heads']==41
    if '--source-only' in sys.argv:
        print(json.dumps(dict(status='PASS',coverage=expected,source_generation_reproduced=True))); return
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert admitted==receipt['coverage_admitted']; tiny=A.preflight(HERE/'preflight.json')
    profile=A.domain_check([src['rows'][p] for p in TRAIN],PARAM,src['key']); fitted=0; target=None; control=None; gate=False
    if admitted:
        control=json.loads((HERE/'control.json').read_bytes()); r=control['result']; local={p:i for i,p in enumerate(TRAIN)}; words=[(local[a],u,local[b],v,l) for a,u,b,v,l in WORDS]
        fitted+=check_fit([src['rows'][p] for p in TRAIN],r,words); assert r['status'] not in ('INFEASIBLE','DOMAIN_EMPTY'),'known valid source exists'
        assert profile['card_states']==r['profile']['card_states'] and profile['slots_remaining']==r['profile']['slots_remaining']
        diagnostic=json.loads((HERE/'assignment_check.json').read_bytes())
        assert diagnostic['status']=='PASS' and diagnostic['model_sha256']==r['model_sha256'] and diagnostic['domain_sha256']==profile['domain_sha256']
        assert diagnostic['variables']==r['model']['variables'] and diagnostic['constraints_checked']==r['model']['constraints']
        assert diagnostic['code_sha256']==hashlib.sha256((HERE/'assignment_check.py').read_bytes()).hexdigest()
        pairs=alignment(r['decoded'],[src['inputs'][p] for p in TRAIN]) if 'key' in r else None
        assert (None if pairs is None else [list(x) for x in pairs])==control['alignment'] and A.digest(pairs)==control['alignment_freeze_sha256']
        decoded,_=A.decode(src['rows'],r['key'],PARAM) if 'key' in r else (None,None); assert decoded==control['full_decoded']
        mapping=dict(pairs) if pairs is not None else None
        aligned=[[mapping.get(v) for v in decoded[p]] for p in RESERVE] if mapping is not None and decoded is not None else None
        assert aligned==control['aligned_reserve']; gate=aligned==[src['inputs'][p] for p in RESERVE]; assert gate==control['gate_pass']
        if gate:
            target=json.loads((HERE/'target.json').read_bytes()); fitted+=check_fit([rows[p] for p in TRAIN],target['result'],words)
            decoded,_=A.decode(rows,target['result']['key'],PARAM) if 'key' in target['result'] else (None,None)
            assert decoded==target['full_decoded'] and target['retrospective']
    assert gate==receipt['gate_pass']==receipt['target_admitted']
    report=dict(status='PASS',**tiny,coverage=expected,source_generation_reproduced=True,known_source_domain_witness=profile,
                fitted_training_cells=fitted,control_status=control['result']['status'] if control else None,
                known_complete_source_model_assignment_checked=bool(control),
                prediction_gate=gate,target_status=target['result']['status'] if target else None,
                native_infeasibility_independently_proved=False,no_plaintext_claim=True,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_helper_sha256=hashlib.sha256(HELPER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
