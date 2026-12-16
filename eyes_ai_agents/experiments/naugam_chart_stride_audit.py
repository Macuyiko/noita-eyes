"""Audit the coverage of all translated length-27 constant-stride readable sets."""
from hashlib import sha256
from pathlib import Path
import json
here=Path(__file__).parent
files=[]
def read(name):
    p=here/(name+'.json')
    files.append(p)
    r=json.loads(p.read_bytes())
    for name,digest in r['hashes'].items():
        q=here.parent/'data'/name if name=='corpus.json' else here/name
        assert sha256(q.read_bytes()).hexdigest()==digest,q
    return r['results']

cases={}
for group in ('guarded','unguarded'):
    for r in read('naugam_chart_'+group+'_stride'):
        k=(33,r['stride'],r['start'])
        assert k not in cases
        cases[k]=r['status']
for r in read('naugam_chart_stride_remaining'):
    k=(33,r['stride'],r['start'])
    assert cases[k]=='open' and r['independent_interval_exclusion']
    cases[k]='excluded'
private=read('naugam_chart_stride_private')
for r in private:
    if r['d']==30 and r['failed']:
        for start in (0,1):cases[30,r['stride'],start]='excluded'
for r in read('naugam_chart_stride_30'):
    k=(30,r['stride'],r['start'])
    assert k not in cases
    cases[k]=r['status']
for name in ('naugam_chart_stride_last','naugam_chart_stride_deep'):
    for r in read(name):
        k=(30,r['stride'],r['start'])
        assert cases[k]=='open'
        cases[k]=r['status']
assert all(v=='excluded' for v in cases.values())
assert set(cases)=={(d,u,b) for d in (33,30) for u in range(1,42) for b in (0,1)}
def canonical(heads):
    return min(tuple(sorted((i+h)%83 for i in heads)) for h in range(83))
shapes=[canonical([u*j%83 for j in range(27)]) for u in range(1,83)]
assert len(set(shapes))==41 and all(shapes[u-1]==shapes[82-u] for u in range(1,42))
out=dict(open_cases=[k for k,v in cases.items() if v!='excluded'],checked=len(cases),private_exclusions={d:sum(bool(r['failed']) for r in private if r['d']==d) for d in (33,30)},coords='Nine full corpus panels, raw0 and raw1 start. Chart {a+j*u mod 83 : 0<=j<27}, any a, any nonzero u, arbitrary injective placement of characters, arbitrary common initial deck. Subsets inherit exclusions. Earliest certificate varies by case. No plaintext assumptions. Target previously exposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in [*files,Path(__file__)]})
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2))
print(out['checked'],out['open_cases'],out['private_exclusions'])
