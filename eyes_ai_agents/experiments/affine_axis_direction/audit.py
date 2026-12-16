import hashlib
import importlib.util
import json
import math
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_axis_completion'
spec=importlib.util.spec_from_file_location('independent_line_checker',PRIOR/'audit.py')
Y=importlib.util.module_from_spec(spec); spec.loader.exec_module(Y)

def equivalent(proof,a=0,b=1):
    classes=[]
    for event in proof:
        if event['kind']=='line': classes.append({event['line']})
        else:
            x,y=event['left'],event['right']; overlap=[c for c in classes if x in c or y in c]; combined=set().union(*overlap)
            for c in overlap: classes.remove(c)
            classes.append(combined)
    return any(a in c and b in c for c in classes)

def period3(ops):
    original=ops[3]; completed=original.copy(); added=set()
    for start,middle in original.items():
        if middle not in original: continue
        end=original[middle]
        if len({start,middle,end})!=3: continue
        if end in completed: assert completed[end]==start
        else: assert start not in completed.values(); completed[end]=start; added.add((end,start))
    direct=ops[:3]+[completed]
    return direct+[{y:x for x,y in op.items()} for op in direct],added

def check_shear(trial,direct,point=None):
    ops,added=period3(Y.branch(direct,trial['case'])); assert added==set(map(tuple,trial['added']))
    seeds=[set(s) for s in trial['seeds']]; assert seeds[0]==set(trial['case']['axis']) and len(seeds[0])==9
    graph={}
    for x,y in ops[3].items():
        if x!=y: graph.setdefault(x,set()).add(y); graph.setdefault(y,set()).add(x)
    components=[]; remaining=set(graph)
    while remaining:
        found={min(remaining)}; stack=list(found)
        while stack:
            for x in graph[stack.pop()]:
                if x not in found: found.add(x); stack.append(x)
        remaining-=found; components.append(found)
    assert {frozenset(c) for c in components}=={frozenset(s) for s in seeds[1:]}
    assert trial['direction_seeds']==[[1,i] for i in range(2,len(seeds))]+[[0,1]]
    return Y.replay(trial,ops,point,explicit=True)

def classification(records):
    expected=[]
    for a in range(1,9):
        for b in range(9):
            if a==2 or (a,b)==(1,0): continue
            permutation={x*9+y:Y.add(x,Y.mul(b,y))*9+Y.mul(a,y) for x in range(9) for y in range(9)}
            lengths=[]; unseen=set(range(81))
            while unseen:
                start=min(unseen); found={start}; v=permutation[start]
                while v!=start: assert v not in found; found.add(v); v=permutation[v]
                lengths.append(len(found)); unseen-=found
            order=math.lcm(*lengths); axis=(1,0); displacement=(b,Y.sub(a,1)); parallel=Y.cross(axis,displacement)==0
            assert (order==3)==parallel and order in [3,4,8]
            expected.append(dict(a=a,b=b,order=order,axis_parallel=parallel))
    assert expected==records and len(expected)==62
    return dict(Counter(r['order'] for r in records))

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    classes=classification(json.loads((HERE/'classification.json').read_bytes()))
    fixtures=json.loads((PRIOR/'controls.json').read_bytes()); controls=json.loads((HERE/'controls.json').read_bytes()); control_steps=0
    for fixture,item in zip(fixtures,controls):
        direct=[{int(x):y for x,y in op.items()} for op in fixture['direct']]; point={int(x):tuple(p) for x,p in fixture['point'].items()}; extra=set(fixture['extras'])
        for op in direct: Y.affine_check(op,point,extra)
        axis=sorted(fixture['axis']); v=Y.vector(point[axis[0]],point[axis[1]])
        source,dest=next((x,y) for x,y in direct[3].items() if x!=y); u=Y.vector(point[source],point[dest]); parallel=Y.cross(v,u)==0
        if parallel:
            assert item['kind']=='SHEAR'; control_steps+=check_shear(item['trial'],direct,point)
        else:
            assert item['kind']=='SEMISIMPLE' and not equivalent(fixture['trial']['result']['proof'])
            control_steps+=Y.replay(fixture['trial'],Y.branch(direct,fixture['trial']['case']),point)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert len(rows)==9 and sum(map(len,rows.values()))==1036; direct=[]
    for a,u,b,v,l in Y.WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); op=dict(pairs); assert all(op[x]==y for x,y in pairs); direct.append(op)
    old=[r for r in json.loads((PRIOR/'target.json').read_bytes())['results'] if r['result']['status']=='FIXED_POINT']; assert len(old)==84
    target=json.loads((HERE/'target.json').read_bytes()); assert not target['unstarted'] and len(target['records'])==84
    shear_stats=Counter(); semi_stats=Counter(); rejected=[]; new_steps=old_steps=0
    for i,(prior,record) in enumerate(zip(old,target['records'])):
        assert record['index']==i and record['case']==prior['case']
        new_steps+=check_shear(record['shear'],direct); status=record['shear']['result']['status']; shear_stats[status]+=1
        old_steps+=Y.replay(prior,Y.branch(direct,prior['case']))
        same=equivalent(prior['result']['proof']); semi='DIRECTION_CONTRADICTION' if same else 'NO_FORCED_EQUALITY'
        assert record['semisimple_status']==semi; semi_stats[semi]+=1
        if status=='CAPACITY_CONTRADICTION': rejected.append(record['case'])
    assert dict(shear_stats)==receipt['stats']['shear'] and dict(semi_stats)==receipt['stats']['semisimple']
    possible=[r['case'] for r in target['records'] if r['shear']['result']['status']!='CAPACITY_CONTRADICTION']
    possible_fixed=set().union(*(set(c['axis'])|set(c['extras']) for c in possible))
    already_fixed_possible=set().union(*(set(r['case']['axis'])|set(r['case']['extras']) for r in old))
    additional_nonfixed=sorted(already_fixed_possible-possible_fixed)
    assert additional_nonfixed==[3,4,7,10,31,34,40,41,55,66,75,78]
    out=dict(status='PASS',classification=classes,controls=len(controls),control_proof_records=control_steps,cases=84,new_proof_records=new_steps,reused_proof_records=old_steps,
        shear_statuses=dict(shear_stats),semisimple_statuses=dict(semi_stats),rejected=rejected,additional_nonfixed_only_if_order3=additional_nonfixed,
        surviving_shear_exceptional_pairs=len({tuple(c['extras']) for c in possible}),no_embedding_or_key=True,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
