import hashlib
import json
from collections import Counter
from pathlib import Path

p=Path(__file__).resolve().parent;root=p.parent.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
r=json.loads((p/'result.json').read_text());controls=json.loads((p/'controls.json').read_text())
c=json.loads((root/'data/corpus.json').read_text())['full']
assert r['input_sha256']==sha(root/'data/corpus.json') and r['plan_sha256']==sha(p/'PLAN.md')
assert r['code_sha256']==sha(p/'run.py') and r['controls_sha256']==sha(p/'controls.json')
def motifs(data):
    counts=Counter(tuple(a[i:i+4]) for a in data.values() for i in range(len(a)-3))
    return {k:v for k,v in counts.items() if v>=2}
def occurrences(a,word):
    return sum(tuple(a[i:i+len(word)])==tuple(word) for i in range(len(a)-len(word)+1))
def exhaustive(data):
    suffix=[(n,i,a[i:]) for n,a in data.items() for i in range(len(a))]
    best={k:dict(length=0,witness=None) for k in ('deranged','nonliteral')}
    for ix,(an,i,a) in enumerate(suffix):
        for bn,j,b in suffix[ix+1:]:
            if min(len(a),len(b))<=min(x['length'] for x in best.values()):continue
            forward={};reverse={};length=0;deranged=0;different=False;all_different=True
            for x,y in zip(a,b):
                if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):break
                forward[x]=y;reverse[y]=x;length+=1
                different|=(x!=y);all_different&=(x!=y)
                if all_different:deranged=length
            if deranged>best['deranged']['length']:best['deranged']=dict(length=deranged,witness=[an,i,bn,j,deranged])
            if different and length>best['nonliteral']['length']:best['nonliteral']=dict(length=length,witness=[an,i,bn,j,length])
    return best
protected=motifs(c);seen=set();diagnostics=[]
for record in controls:
    assert record['status']=='ADMITTED' and 1<=record['attempts']<=32
    out=record['full'];assert list(out)==list(c) and motifs(out)==protected
    key=json.dumps(out,sort_keys=True);assert key not in seen;seen.add(key)
    changed=sum(x!=y for n in c for x,y in zip(c[n],out[n]))
    assert changed==record['changed'] and changed>=64
    for n,a in c.items():
        b=out[n];assert len(a)==len(b) and Counter(a)==Counter(b)
        assert Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
        assert a[:4]==b[:4] and a[-1]==b[-1]
        # Independently merge protected edge spans; every resulting long path
        # must survive in this same panel with at least its original multiplicity.
        spans=[(i,i+3) for i in range(len(a)-3) if tuple(a[i:i+4]) in protected]+[(0,3)]
        merged=[]
        for start,end in sorted(spans):
            if merged and start<=merged[-1][1]:merged[-1][1]=max(end,merged[-1][1])
            else:merged.append([start,end])
        for start,end in merged:
            word=a[start:end+1]
            assert occurrences(b,word)>=occurrences(a,word)
    calculated=exhaustive(out)
    expected=next(x['statistic'] for x in r['controls'] if x['seed']==record['seed'])
    assert calculated==expected
    for metric,s in calculated.items():
        an,i,bn,j,length=s['witness']
        diagnostics.append(dict(seed=record['seed'],metric=metric,length=length,
                                source_distinct=len(set(out[an][i:i+length])),
                                same_panel=an==bn,offset=j-i if an==bn else None))
assert len(controls)==len(r['controls'])==16 and exhaustive(c)==r['actual']
assert len(set(c['E4'][68:102]))==len(set(c['W4'][71:105]))==27
assert r['ranks']=={k:sum(x['statistic'][k]['length']>=r['actual'][k]['length'] for x in r['controls']) for k in r['actual']}
source=[(7*i+i//9)%17 for i in range(40)];dest=[x+29 for x in source]
assert exhaustive({'A':source,'B':dest})==r['calibration']
assert r['calibration']['deranged']['length']==40
dest[1]=dest[0];assert source[0]!=source[1] and dest[0]==dest[1]
out=dict(status='PASS',result_sha256=sha(p/'result.json'),audit_code_sha256=sha(Path(__file__)),
         actual=r['actual'],control_count=16,diagnostics=diagnostics,
         post_evaluation_diagnostic='Distinct-label counts and same-panel offsets are descriptive only; no changed primary statistic')
(p/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',actual=r['actual'],control_count=16,result_sha256=out['result_sha256'])))
