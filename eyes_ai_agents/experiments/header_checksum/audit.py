"""Check certificates with explicit power sums; no search-code imports."""
import hashlib
import json
import random
from pathlib import Path

P=Path(__file__).resolve().parent;R=P.parents[1];Q=83
o=json.loads((P/'result.json').read_text())
full=json.loads((R/'data/corpus.json').read_text())['full']
names=o['training']+o['evaluation']
assert names==list(full) and sum(map(len,full.values()))==1036
for key,path in [('corpus_sha256',R/'data/corpus.json'),('code_sha256',P/'checksums.py'),('plan_sha256',P/'PLAN.md')]:
    assert hashlib.sha256(path.read_bytes()).hexdigest()==o[key]

def row(a,r):
    body=a[1:];n=len(body)
    return [sum(v*pow(r,n-1-j,Q)for j,v in enumerate(body))%Q,pow(r,n,Q),n%Q,1]

totals={'contradictions':0,'witnesses':0,'evaluation_cells':0}
def audit(dataset,headers,answers):
    assert [x['r']for x in answers]==list(range(Q))
    for answer in answers:
        rows=[row(dataset[n],answer['r'])for n in names]
        if answer['status']=='CONTRADICTION':
            w=answer['weights'];assert len(w)==6 and all(0<=x<Q for x in w)
            assert all(sum(w[i]*rows[i][col]for i in range(6))%Q==0 for col in range(4))
            residue=sum(w[i]*headers[i]for i in range(6))%Q
            assert residue==answer['residual'] and residue!=0
            totals['contradictions']+=1
        else:
            assert answer['status']=='COMPATIBLE'
            key=answer['coefficients'];assert len(key)==4 and all(0<=x<Q for x in key)
            predicted=[sum(a*b for a,b in zip(key,x))%Q for x in rows]
            assert predicted[:6]==headers[:6]
            assert predicted[6:]==answer['predicted_headers']
            assert [a==b for a,b in zip(predicted[6:],headers[6:])]==answer['evaluation_matches']
            totals['witnesses']+=1;totals['evaluation_cells']+=3

rng=random.Random(220001)
for plant in o['plants']:
    assert plant['coefficients']==[rng.randrange(Q)for _ in range(4)]
    headers=[sum(a*b for a,b in zip(row(full[n],plant['r']),plant['coefficients']))%Q for n in names]
    assert headers==plant['headers']
    audit(full,headers,plant['answers'])
    answer=plant['answers'][plant['r']]
    assert answer['status']=='COMPATIBLE' and all(answer['evaluation_matches'])
for i,ds in enumerate(o['datasets']):
    key=ds['permutation']
    if i==0:
        assert ds['name']=='actual' and key is None;data=full
    else:
        expected=list(range(Q));random.Random(220100+i).shuffle(expected)
        assert key==expected and sorted(key)==list(range(Q))
        data={n:[key[x]for x in full[n]]for n in names}
    assert hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest()==ds['key_sha256']
    headers=[data[n][0]for n in names];assert headers==ds['headers']
    audit(data,headers,ds['answers'])
assert all(x['status']=='CONTRADICTION'for x in o['datasets'][0]['answers'])
report=dict(status='PASS',scope='All 1411 root records, explicit power-sum features and linear certificates; all eight planted forecasts and all actual/control fits',totals=totals,
    result_sha256=hashlib.sha256((P/'result.json').read_bytes()).hexdigest(),
    audit_code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
