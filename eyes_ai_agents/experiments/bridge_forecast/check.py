import hashlib
import json
from collections import Counter
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=json.loads((p/'freeze.json').read_text());r=json.loads((p/'result.json').read_text())
c=json.loads((root/'data/corpus.json').read_text())['full']
assert sum(map(len,c.values()))==1036
assert f['input_sha256']==sha(root/'data/corpus.json') and f['plan_sha256']==sha(p/'PLAN.md')
assert f['code_sha256']==sha(p/'prepare.py') and r['code_sha256']==sha(p/'evaluate.py')
assert r['freeze_sha256']==sha(p/'freeze.json')
def edges(data):
    m={(data['E4'][i],data['E5'][i+1]) for i in range(57,90)}
    n={(data['E4'][i],data['W4'][i+3]) for i in range(68,102)}
    comp={(y,z) for x,y in m for xx,z in n if x==xx}
    return m,n,comp
m,n,comp=edges(c)
assert sorted(m)==list(map(tuple,f['actual']['M'])) and sorted(n)==list(map(tuple,f['actual']['N']))
assert sorted(comp)==list(map(tuple,f['actual']['composite']))
used={('E4',i) for i in range(57,102)}|{('E5',i) for i in range(58,91)}|{('W4',i) for i in range(71,105)}
assert len(f['actual']['queries'])==len(r['queries'])==23
counts=Counter()
for index,(q,ev,g) in enumerate(zip(f['actual']['queries'],r['queries'],f['affine_control']['queries'])):
    left=index<11;pos=57+index if left else 90+index-11
    source=('E5',pos+1) if left else ('W4',pos+3)
    target=('W4',pos+3) if left else ('E5',pos+1)
    assert source in used and target not in used
    assert q['input']==list(source) and q['target']==list(target) and q['reference_position']==pos
    value=c[source[0]][source[1]];assert q['input_raw']==value
    candidates=[z for y,z in comp if y==value] if left else [y for y,z in comp if z==value]
    assert len(candidates)<=1
    expected=candidates[0] if candidates else None
    assert q['predicted']==expected and q['status']==('PREDICTED' if candidates else 'UNKNOWN')
    actual=c[target[0]][target[1]]
    outcome='UNKNOWN' if not candidates else ('CORRECT' if expected==actual else 'WRONG')
    assert ev==dict(**q,actual=actual,outcome=outcome)
    assert g['status']==q['status'] and g['predicted']==(None if expected is None else (17*expected+9)%83)
    counts[outcome]+=1
assert dict(counts)==r['counts']=={'UNKNOWN':14,'WRONG':7,'CORRECT':2}
assert all((c['E5'][i+1],c['W4'][i+3]) in comp for i in range(68,90))
assert f['actual']['entailed_overlap_count']==r['entailed_checks_not_predictions']==22
plant={'E4':[(i-57)%27 for i in range(119)],
       'E5':[(17*((i-58)%27)+9)%83 for i in range(114)],
       'W4':[(23*((i-60)%27)+7)%83 for i in range(120)]}
pm,pn,pc=edges(plant)
for index in range(23):
    left=index<11;pos=57+index if left else 90+index-11
    x,y=plant['E5'][pos+1],plant['W4'][pos+3]
    assert (x,y) in pc
damaged={name:a.copy() for name,a in plant.items()}
damaged['W4'][60]=(damaged['W4'][60]+1)%83;damaged['E5'][91]=(damaged['E5'][91]+1)%83
assert edges(damaged)==(pm,pn,pc)
assert sum((damaged['E5'][pos+1],damaged['W4'][pos+3]) not in pc for pos in list(range(57,68))+list(range(90,102)))==2
assert f['recovery']==dict(correct=23,damage_failures=2,freeze_unchanged=True)
# The two matches were already within another documented relation, not a new discovery.
relations=json.loads((root/'data/relations.json').read_text())['windows']
assert ['E4',68,'E5',69,30] in relations
correct_targets=[ev['target'] for ev in r['queries'] if ev['outcome']=='CORRECT']
assert correct_targets==[['E5',96],['E5',98]]
assert all(69<=pos<99 for name,pos in correct_targets)
out=dict(status='PASS',result_sha256=sha(p/'result.json'),freeze_sha256=sha(p/'freeze.json'),
         audit_code_sha256=sha(Path(__file__)),counts=dict(counts),entailed_not_forecasts=22,
         fit_targets_disjoint=True,correct_targets_already_in_recorded_relation=correct_targets,
         relations_sha256=sha(root/'data/relations.json'))
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
