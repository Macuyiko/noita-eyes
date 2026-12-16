import hashlib
import importlib.util
import itertools
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
CHECK=ROOT/'experiments/naugam_transport_hall/audit.py'
spec=importlib.util.spec_from_file_location('independent_quotient',CHECK)
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
digest=A.A.digest

def validate(dom,edges,result):
    assert result['input_sha256']==digest([dom,[[a,b,rows] for (a,b),rows in sorted(edges.items())]])
    if 'assignment' not in result: return
    values=result['assignment']; assert len(values)==len(dom) and digest(values)==result['assignment_sha256']
    assert all(0<=v<mask.bit_length() and mask>>v&1 for v,mask in zip(values,dom))
    assert all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in edges.items())

def physical_violations(tr,groups,values,param):
    p,d,s,k=param; collisions=[]; coupling=[]
    for v,live in enumerate(tr['live']):
        positions=[values[groups[v,c]] for c in sorted(live)]
        if len(set(positions))<len(positions): collisions.append(v)
    for w in range(1,len(tr['parent'])):
        v,eye=tr['parent'][w]; head=values[groups[v,eye]]; assert head<k
        partner=(head+d)%p
        for card in tr['live'][w]:
            before=values[groups[v,card]]; after=values[groups[w,card]]
            expected=((partner if card==eye else head if before==partner else before)+s)%p
            if after!=expected: coupling.append([v,w,card,before,after,expected])
    root=[values[groups[0,c]] for c in sorted(tr['live'][0])]
    return dict(occupancy_collision_states=len(collisions),first_collision_state=collisions[0] if collisions else None,
        actual_swap_transition_violations=len(coupling),first_actual_swap_violation=coupling[0] if coupling else None,
        root_card_positions=len(root),root_distinct_positions=len(set(root)))

def check_case(rows,result,key=None,log_name=None):
    tr,groups,dom,_,packed=A.reconstruct(rows,A.PARAM,A.WORDS)
    edges={(a,b):matrix for a,b,matrix,_ in packed}; validate(dom,edges,result)
    assert result['status']=='SAT' and result['threads']==16 and result['budget']==600
    if key is not None:
        known={}
        for row,path in zip(rows,tr['paths']):
            deck=key[:]; node=0
            for c,w in zip(row,path):
                for card in tr['live'][node]:
                    i=groups[node,card]; pos=deck.index(card); assert known.setdefault(i,pos)==pos
                h=deck.index(c); assert h<41; j=(h+33)%83
                deck[h],deck[j]=deck[j],deck[h]; deck=deck[-8:]+deck[:-8]; node=w
        assert all(mask>>known[i]&1 for i,mask in enumerate(dom))
        assert all(matrix[known[a]]>>known[b]&1 for (a,b),matrix in edges.items())
    violations=physical_violations(tr,groups,result['assignment'],A.PARAM)
    phase={}
    if log_name is not None:
        raw=(HERE/(log_name+'.log')).read_text(); assert hashlib.sha256(raw.encode()).hexdigest()==result['log_sha256']
        match=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',raw)
        assert match is not None and int(match[2])==16
        phase=dict(search_started_at_seconds=float(match[1]),native_seconds=result['native_seconds'])
    return dict(variables=len(dom),binary_pairs=len(edges),profile=result['profile'],assignment_sha256=result['assignment_sha256'],phase=phase,physical_violations=violations)

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    small=json.loads((HERE/'preflight.json').read_bytes()); assignments=0
    for case in small:
        dom=case['domains']; edges={(a,b):matrix for a,b,matrix in case['relations']}; count=0
        for values in itertools.product(range(case['alphabet']),repeat=len(dom)):
            assignments+=1
            if all(mask>>v&1 for mask,v in zip(dom,values)) and all(matrix[values[a]]>>values[b]&1 for (a,b),matrix in edges.items()): count+=1
        assert count==case['valid_count'] and ('assignment' in case['result'])==bool(count)
        validate(dom,edges,case['result'])
    controls=[]
    for item in json.loads((HERE/'controls.json').read_bytes()):
        src=json.loads((ROOT/'experiments'/item['source']/'source.json').read_bytes())
        assert item['rows_sha256']==digest(src['rows']) and item['key_sha256']==digest(src['key'])
        controls.append(check_case(src['rows'],item['result'],src['key'],item['source']))
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in A.A.NAMES]; assert sum(map(len,raw))==1036
    rows=[row[1:] for row in raw]; target=json.loads((HERE/'target.json').read_bytes()); assert target['rows_sha256']==digest(rows)
    checked=check_case(rows,target['result'],log_name='target')
    abort=json.loads((HERE/'abort_v1.json').read_text(encoding='utf-8-sig')); assert abort['status']=='ABORTED_IMPLEMENTATION_ERROR'
    assert hashlib.sha256((HERE/'run_v1.py').read_bytes()).hexdigest()==abort['producer_sha256']
    out=dict(status='PASS',tiny_cases=len(small),exhaustive_assignments=assignments,controls=controls,target=checked,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        abort_v1_sha256=hashlib.sha256((HERE/'abort_v1.json').read_bytes()).hexdigest(),independent_builder_sha256=hashlib.sha256(CHECK.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
