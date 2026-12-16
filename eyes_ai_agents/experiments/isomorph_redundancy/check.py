import hashlib
import json
from collections import Counter
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());controls=json.loads((p/'controls.json').read_text());c=json.loads((root/'data/corpus.json').read_text())['full']
for field,path in [('input_sha256',root/'data/corpus.json'),('plan_sha256',p/'PLAN.md'),
                   ('code_sha256',p/'run.py'),('controls_sha256',p/'controls.json'),
                   ('helper_sha256',p.parent/'isomorph_context_null/run.py')]:assert r[field]==sha(path)
def repeated(data):
    q=Counter(tuple(a[i:i+4]) for a in data.values() for i in range(len(a)-3))
    return {k:v for k,v in q.items() if v>1}
def occurrences(a,word):return sum(tuple(a[i:i+len(word)])==tuple(word) for i in range(len(a)-len(word)+1))
def exhaustive(data):
    suffix=[(n,i,a[i:]) for n,a in data.items() for i in range(len(a))]
    best=dict(score=0,length=0,distinct=0,witness=None)
    for k,(an,i,a) in enumerate(suffix):
        for bn,j,b in suffix[k+1:]:
            if min(len(a),len(b))<=best['score']:continue
            f={};g={};length=0
            for x,y in zip(a,b):
                if x==y or (x in f and f[x]!=y) or (y in g and g[y]!=x):break
                f[x]=y;g[y]=x;length+=1
            score=length-len(f)
            if (score,length)>(best['score'],best['length']):best=dict(score=score,length=length,distinct=len(f),witness=[an,i,bn,j,length])
    return best
assert sum(map(len,c.values()))==1036
motifs=repeated(c);seen={json.dumps(c,sort_keys=True)}
assert len(controls)==len(r['controls'])==16
for i,control in enumerate(controls):
    assert control['seed']==234000+i and control['status']=='ADMITTED' and 1<=control['attempts']<=32
    out=control['full'];key=json.dumps(out,sort_keys=True);assert key not in seen;seen.add(key)
    assert repeated(out)==motifs and list(out)==list(c)
    assert sum(x!=y for n in c for x,y in zip(c[n],out[n]))==control['changed']>=64
    for n,a in c.items():
        b=out[n];assert len(a)==len(b) and Counter(a)==Counter(b)
        assert Counter(zip(a,a[1:]))==Counter(zip(b,b[1:])) and a[:4]==b[:4] and a[-1]==b[-1]
        spans=[(j,j+3) for j in range(len(a)-3) if tuple(a[j:j+4]) in motifs]+[(0,3)];merged=[]
        for start,end in sorted(spans):
            if merged and start<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],end)
            else:merged.append([start,end])
        for start,end in merged:
            word=a[start:end+1];assert occurrences(b,word)>=occurrences(a,word)
    assert exhaustive(out)==r['controls'][i]['statistic']
assert exhaustive(c)==r['actual']
assert r['at_least_actual']==sum(x['statistic']['score']>=r['actual']['score'] for x in r['controls'])==0
source=[(7*i+i//9)%17 for i in range(40)];dest=[x+29 for x in source]
assert exhaustive({'A':source,'B':dest})==r['calibration']['positive']
assert exhaustive({'A':list(range(60)),'B':[(x+29)%83 for x in range(60)]})==r['calibration']['all_distinct']
dest[1]=dest[0];assert source[0]!=source[1] and dest[0]==dest[1]
an,i,bn,j,length=r['actual']['witness'];a=c[an][i:i+length];b=c[bn][j:j+length]
groups=[]
for x in dict.fromkeys(a):
    positions=[k for k,z in enumerate(a) if z==x]
    if len(positions)>1:groups.append(dict(source_raw=x,target_raw=b[positions[0]],relative_positions=positions,
                                         source_positions=[i+k for k in positions],target_positions=[j+k for k in positions]))
assert sum(len(x['relative_positions'])-1 for x in groups)==r['actual']['score']==7
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         actual=r['actual'],control_scores=[x['statistic']['score'] for x in r['controls']],
         repeated_groups=groups,meaning='Retrospective comparison; not p-value, plaintext alignment or cipher identification')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
