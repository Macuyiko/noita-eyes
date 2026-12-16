import gzip
import hashlib
import importlib.util
import itertools
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_axis_completion'
spec=importlib.util.spec_from_file_location('independent_geometry',PRIOR/'audit.py')
Y=importlib.util.module_from_spec(spec); spec.loader.exec_module(Y)
SHEAR_CHECK=ROOT/'experiments/affine_axis_direction/audit.py'
spec=importlib.util.spec_from_file_location('independent_shear',SHEAR_CHECK)
Z=importlib.util.module_from_spec(spec); spec.loader.exec_module(Z)

def trajectory_components(ops):
    graph={}
    for x,y in ops[3].items():
        if x!=y: graph.setdefault(x,set()).add(y); graph.setdefault(y,set()).add(x)
    remaining=set(graph); out=[]
    while remaining:
        found={min(remaining)}; stack=list(found)
        while stack:
            for v in graph[stack.pop()]:
                if v not in found: found.add(v); stack.append(v)
        remaining-=found; out.append(found)
    assert len(out)==2
    return out

def check_trial(record,ops,point=None):
    axis=set(record['case']['axis']); first=record['first']; second=record['second']; seeds=[set(s) for s in record['seeds']]
    assert len(axis)==9 and first in axis and second in axis and seeds[0]==axis and len(seeds)==3
    assert seeds[1]&axis=={first} and seeds[2]&axis=={second}
    original=[seeds[1]-{first},seeds[2]-{second}]
    assert {frozenset(s) for s in original}=={frozenset(s) for s in trajectory_components(ops)}
    assert record['direction_seeds']==[[1,2]]
    if point:
        for line,label in zip(original,[first,second]):
            a,b=sorted(line)[:2]; v=Y.vector(point[a],point[b]); meeting=[]
            for candidate in axis:
                if Y.cross(v,Y.vector(point[a],point[candidate]))==0: meeting.append(candidate)
            assert meeting==[label]
    return Y.replay(record,ops,point,explicit=True)

def primitive():
    counts=Counter(); checked=0
    for a in range(1,9):
        for b in range(9):
            if a==2 or (a,b)==(1,0): continue
            displacement=(b,Y.sub(a,1))
            for x in range(9):
                for y in range(1,9):
                    meeting=[c for c in range(9) if Y.cross(displacement,(Y.sub(c,x),Y.neg(y)))==0]
                    assert len(meeting)==(0 if a==1 else 1); counts[len(meeting)]+=1; checked+=1
    return dict(normal_forms=62,off_axis_cases=checked,intersection_counts={str(k):v for k,v in counts.items()})

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    assert primitive()==json.loads((HERE/'primitive.json').read_bytes())
    fixtures=json.loads((PRIOR/'controls.json').read_bytes()); controls=json.loads((HERE/'controls.json').read_bytes()); control_steps=0
    for i,(fixture,control) in enumerate(zip(fixtures,controls)):
        assert control['index']==i; direct=[{int(x):y for x,y in op.items()} for op in fixture['direct']]; case=fixture['trial']['case']
        point={int(x):tuple(p) for x,p in fixture['point'].items()}; extras=set(fixture['extras'])
        for op in direct: Y.affine_check(op,point,extras)
        ops=Y.branch(direct,case)
        if control['kind']=='SHEAR':
            for line in trajectory_components(ops):
                a,b=sorted(line)[:2]; direction=Y.vector(point[a],point[b])
                assert not any(Y.cross(direction,Y.vector(point[a],point[x]))==0 for x in case['axis'])
            assert control['intersections']==[[],[]]
        else:
            assert control['kind']=='NON_SHEAR'; trial=control['trial']; assert trial['case']==case
            assert control['intersections']==[[trial['first']],[trial['second']]]
            control_steps+=check_trial(trial,ops,point)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert len(rows)==9 and sum(map(len,rows.values()))==1036; direct=[]
    for a,u,b,v,l in Y.WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); op=dict(pairs)
        assert all(op[x]==y for x,y in pairs) and len(op)==len(set(op.values())); direct.append(op)
    old=[r for r in json.loads((PRIOR/'target.json').read_bytes())['results'] if r['result']['status']=='FIXED_POINT']; assert len(old)==84
    cases=[r['case'] for r in old]; ops=[Y.branch(direct,case) for case in cases]
    summary=json.loads((HERE/'summary.json').read_bytes()); stats=Counter(); per_axis=[Counter() for _ in cases]; stream_hash=hashlib.sha256(); count=proof_records=0
    with gzip.open(HERE/'target.jsonl.gz','rb') as stream:
        for raw in stream:
            stream_hash.update(raw); record=json.loads(raw); i=count//81; axis=cases[i]['axis']; position=count%81
            assert record['index']==i and record['case']==cases[i] and record['first']==axis[position//9] and record['second']==axis[position%9]
            proof_records+=check_trial(record,ops[i]); status=record['result']['status']; stats[status]+=1; per_axis[i][status]+=1; count+=1
            if count%1000==0: print('independent branches',count,'PASS',flush=True)
    assert count==summary['completed']==receipt['completed'] and summary['total_branches']==6804
    assert stream_hash.hexdigest()==summary['uncompressed_sha256'] and dict(stats)==summary['statuses']==receipt['statuses']
    assert summary['unstarted']==receipt['unstarted']==6804-count
    for case,counter,item in zip(cases,per_axis,summary['per_axis']): assert item==dict(case=case,statuses=dict(counter),completed=sum(counter.values()))
    excluded=[i for i,counter in enumerate(per_axis) if counter.get('CAPACITY_CONTRADICTION',0)==81]
    possible=[i for i in range(84) if i not in excluded]
    shear=json.loads((ROOT/'experiments/affine_axis_direction/target.json').read_bytes())['records']; assert len(shear)==84
    shear_audit=json.loads((ROOT/'experiments/affine_axis_direction/audit.json').read_bytes()); assert shear_audit['audit_sha256']==hashlib.sha256(SHEAR_CHECK.read_bytes()).hexdigest()
    shear_possible=[]; shear_steps=0
    for i,(case,item) in enumerate(zip(cases,shear)):
        assert case==item['case']; shear_steps+=Z.check_shear(item['shear'],direct)
        if item['shear']['result']['status']!='CAPACITY_CONTRADICTION': shear_possible.append(i)
    whole=sorted(set(possible)|set(shear_possible)); typed=len(shear_possible)+2*len(possible)
    survivor_counts=[counter.get('FIXED_POINT',0) for counter in per_axis]
    out=dict(status='PASS',primitive_cases=4464,controls=len(controls),control_proof_records=control_steps,target_branches=count,target_proof_records=proof_records,
        statuses=dict(stats),unstarted=6804-count,non_shear_axis_cases_excluded=[cases[i] for i in excluded],non_shear_axis_cases_possible=len(possible),
        surviving_intersection_range=[min(survivor_counts),max(survivor_counts)],reused_shear_proof_records=shear_steps,shear_axis_cases_possible=len(shear_possible),
        whole_axis_cases_possible=len(whole),typed_cases_possible=typed,exceptional_pairs_possible=len({tuple(cases[i]['extras']) for i in whole}),no_embedding_or_key=True,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
