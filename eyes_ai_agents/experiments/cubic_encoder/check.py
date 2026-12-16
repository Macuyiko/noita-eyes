"""Independent polynomial-expansion/inverse-table finite enumeration."""
import hashlib
import json
from collections import Counter
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());c=json.loads((root/'data/corpus.json').read_text())['full']
plants=json.loads((p/'plants.json').read_text())
assert r['input_sha256']==sha(root/'data/corpus.json')
assert r['code_sha256']==sha(p/'run.py') and r['plan_sha256']==sha(p/'PLAN.md')
assert r['plants_sha256']==sha(p/'plants.json')
inverse={x*x*x%83:x for x in range(83)}
assert len(inverse)==83
safe=set(range(83))-{(x-x*x*x)%83 for x in range(83)}
assert len(safe)==28 and sorted(safe)==r['safe']
for k in safe:
    post=[(x*x*x+k)%83 for x in range(83)]
    pre=[(x+k)**3%83 for x in range(83)]
    assert len(set(post))==len(set(pre))==83
    assert all(x!=y for x,y in enumerate(post)) and all(x!=y for x,y in enumerate(pre))
def pairs(data,hold=False):
    out=[]
    for n,a in data.items():
        cut=len(a)*2//3
        out.extend((n,i,a[i-1],a[i]) for i in range(cut if hold else 2,len(a) if hold else cut))
    return out
def dec(mode,a,b,x,y):
    if mode=='PRE':return (inverse[(a*y+b)%83]-a*x-b)%83
    return (-a**3*x**3-3*a*a*b*x*x-3*a*b*b*x+a*y+b-b**3)%83
def audit_fit(data,fit):
    train=pairs(data);hold=pairs(data,True);out={}
    for mode in ('POST','PRE'):
        hist=Counter();firsts=[];frozen=[];best=84;bestkey=None
        for a in range(1,83):
            for b in range(83):
                vals=[dec(mode,a,b,x,y) for n,i,x,y in train]
                support=set(vals);hist[len(support)]+=1
                if len(support)<best:best=len(support);bestkey=[a,b]
                at=next((i for i,k in enumerate(vals) if k not in safe),None)
                if at is None:
                    frozen.append(dict(key=[a,b],training_support=sorted(support),
                                       reserve=[[n,i,dec(mode,a,b,x,y)] for n,i,x,y in hold]))
                else:
                    name,i,_,_=train[at];firsts.append([a,b,name,i,vals[at]])
        expected=dict(rejections=firsts,frozen=frozen,
                      distinct_histogram={str(k):v for k,v in sorted(hist.items())},
                      minimum_distinct=best,minimum_key=bestkey)
        assert expected==fit[mode]
        out[mode]=dict(keys=sum(hist.values()),frozen=len(frozen),minimum_distinct=best)
    return out
plant_checks=[]
for data,cal in zip(plants,r['calibrations']):
    assert list(data['full'])==list(c) and [len(v) for v in data['full'].values()]==[len(v) for v in c.values()]
    mode=data['mode'];truth={(n,i):k for n,i,k in data['selectors']}
    for n,i,x,y in pairs(data['full'])+pairs(data['full'],True):
        assert dec(mode,29,11,x,y)==truth[n,i]
    assert cal['true_key_reserved_correct']==len(pairs(data['full'],True))==348
    assert cal['sign_only'] is True
    n,i,x,y,k=cal['damage'];assert dec(mode,29,11,x,y)==k and k not in safe
    plant_checks.append(audit_fit(data['full'],cal['fit']))
assert sum(map(len,c.values()))==1036 and len(pairs(c))==670 and len(pairs(c,True))==348
actual=audit_fit(c,r['actual'])
control={n:[(17*x+9)%83 for x in a] for n,a in c.items()}
controlled=audit_fit(control,r['affine_control'])
assert actual==controlled and r['control_invariance']=='PASS'
for mode in ('POST','PRE'):
    left={(a,b):(n,i,k) for a,b,n,i,k in r['actual'][mode]['rejections']}
    right={(a,b):(n,i,k) for a,b,n,i,k in r['affine_control'][mode]['rejections']}
    for (a,b),v in left.items():
        aa=a*pow(17,-1,83)%83;assert right[aa,(b-9*aa)%83]==v
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         actual=actual,control=controlled,plants=plant_checks,all_states_shifts_checked=2*83*28,
         coordinate_convention='zero-based header-inclusive half-open; transition identified by current raw position')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
