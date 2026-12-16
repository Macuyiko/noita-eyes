import hashlib
import itertools
import json
import re
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());c=json.loads((root/'data/corpus.json').read_text())['full']
for field,file in [('input_sha256',root/'data/corpus.json'),('code_sha256',p/'run.py'),
                   ('plan_sha256',p/'PLAN.md'),('coordinate_code_sha256',root/'eyes.py'),
                   ('coordinate_raw_sha256',root/'data/raw/messages.txt')]:assert r[field]==sha(file)
# Obtain orientation metadata independently from row lengths, not producer/eyes.
rows={};name=None
for line in (root/'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
    m=re.fullmatch(r'Message \d+ \((East|West) (\d+)\)',line.strip())
    if m:name=m[1][0]+m[2];rows[name]=[]
    elif not line.strip():name=None
    elif name:rows[name].append(line.strip()[:-1])
orient={}
for name,a in rows.items():
    out=[]
    for i in range(0,len(a),2):
        n=(len(a[i])+len(a[i+1]))//3
        out.extend(k%2 for k in range(n))
    orient[name]=out
assert orient==r['orientations']
names=list(c);train={o:set() for o in (0,1)};test={o:set() for o in (0,1)}
for name in names:
    for n,o in zip(c[name],orient[name]):
        (train if name in names[:3] else test)[o].add(n)
assert r['train_count']==sum(len(c[n]) for n in names[:3])==320
assert r['test_count']==sum(len(c[n]) for n in names[3:])==716
def image(n,d,order):
    text=f'{n//25}{n//5%5}{n%5}'
    return sum(d[int(text[order[k]])]*5**(2-k) for k in range(3))
# Factor the independent enumeration: per digit map, find allowed position
# orders separately for each orientation, then take their Cartesian product.
frozen=[];passed=[]
for d in itertools.permutations(range(5)):
    allowed={o:[a for a in itertools.permutations(range(3)) if max(image(n,d,a) for n in train[o])<=82] for o in (0,1)}
    for u,v in itertools.product(allowed[0],allowed[1]):
        key=[list(d),list(u),list(v)];frozen.append(key)
        if all(image(n,d,(u,v)[o])<=82 for o in (0,1) for n in test[o]):passed.append(key)
assert frozen==r['frozen'] and passed==r['passed']
assert passed==[[list(range(5)),list(range(3)),list(range(3))]]
assert r['outputs']==[dict(key=passed[0],values=[n for a in c.values() for n in a])]
assert r['failures']==[dict(key=passed[0],first_failure=None)]
assert r['invariance']=='PASS' and r['negative_survivors']==[] and r['plant_survivors']==[r['planted']]
# The full interval alphabet has no other digit/axis automorphism. This also
# checks the complete planted inverse construction independently of its labels.
autos=[]
for d in itertools.permutations(range(5)):
    for order in itertools.permutations(range(3)):
        if {image(n,d,order) for n in range(83)}==set(range(83)):autos.append((d,order))
assert autos==[(tuple(range(5)),tuple(range(3)))]
assert len({(n//25,n//5%5,n%5) for n in range(84)})==84
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         independent_factored_candidates=4320,train_distinct=len(train[0]|train[1]),
         train_orientation_distinct=[len(train[0]),len(train[1])],
         frozen_count=len(frozen),test_pass_count=len(passed),interval_automorphisms=len(autos))
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
