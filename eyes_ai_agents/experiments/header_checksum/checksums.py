"""Finite mod83 header-checksum pass with explicit linear certificates."""
import hashlib
import json
import random
from pathlib import Path

P=Path(__file__).resolve().parent
R=P.parents[1]
Q=83
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda o:hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def features(body,r):
    value=0
    for x in body:value=(r*value+x)%Q
    return [value,pow(r,len(body),Q),len(body)%Q,1]

def solve(matrix,headers):
    m=[[(x%Q)for x in row]+[h%Q] for row,h in zip(matrix,headers)]
    combination=[[int(i==j)for j in range(len(m))]for i in range(len(m))]
    pivots=[];row=0
    for col in range(4):
        pivot=next((i for i in range(row,len(m))if m[i][col]),None)
        if pivot is None:continue
        m[row],m[pivot]=m[pivot],m[row]
        combination[row],combination[pivot]=combination[pivot],combination[row]
        scale=pow(m[row][col],-1,Q)
        m[row]=[x*scale%Q for x in m[row]]
        combination[row]=[x*scale%Q for x in combination[row]]
        for i in range(len(m)):
            if i==row:continue
            scale=m[i][col]
            m[i]=[(a-scale*b)%Q for a,b in zip(m[i],m[row])]
            combination[i]=[(a-scale*b)%Q for a,b in zip(combination[i],combination[row])]
        pivots.append(col);row+=1
    for i,v in enumerate(m):
        if not any(v[:4]) and v[4]:
            return dict(status='CONTRADICTION',weights=combination[i],residual=v[4],rank=len(pivots))
    coeff=[0]*4
    for i,col in enumerate(pivots):coeff[col]=m[i][4]
    return dict(status='COMPATIBLE',coefficients=coeff,rank=len(pivots),free=[i for i in range(4)if i not in pivots])

def run(full,headers,names):
    out=[]
    for r in range(Q):
        rows=[features(full[n][1:],r)for n in names]
        answer=solve(rows[:6],headers[:6]);answer['r']=r
        if answer['status']=='COMPATIBLE':
            coeff=answer['coefficients']
            answer['predicted_headers']=[sum(a*b for a,b in zip(row,coeff))%Q for row in rows[6:]]
            answer['evaluation_matches']=[a==b for a,b in zip(answer['predicted_headers'],headers[6:])]
        out.append(answer)
    return out

corpus=json.loads((R/'data/corpus.json').read_text());names=corpus['names'];full=corpus['full']
assert sum(map(len,full.values()))==1036
rng=random.Random(220001);plants=[]
for r in [0,1,2,31,37,41,67,82]:
    coeff=[rng.randrange(Q)for _ in range(4)]
    headers=[sum(a*b for a,b in zip(features(full[n][1:],r),coeff))%Q for n in names]
    answers=run(full,headers,names)
    actual=answers[r]
    assert actual['status']=='COMPATIBLE' and all(actual['evaluation_matches'])
    plants.append(dict(r=r,coefficients=coeff,headers=headers,answers=answers))
# Full actual/control fitting occurs only after the recovery assertions above.
datasets=[dict(name='actual',full=full,key=None)]
for i in range(8):
    key=list(range(Q));random.Random(220101+i).shuffle(key)
    datasets.append(dict(name='global_'+str(i),full={n:[key[x]for x in full[n]]for n in names},key=key))
outputs=[]
for ds in datasets:
    headers=[ds['full'][n][0]for n in names]
    outputs.append(dict(name=ds['name'],permutation=ds['key'],key_sha256=digest(ds['key']),
        headers=headers,answers=run(ds['full'],headers,names)))
out=dict(corpus_sha256=sha(R/'data/corpus.json'),code_sha256=sha(Path(__file__)),
    plan_sha256=sha(P/'PLAN.md'),coordinates='zero-based header-inclusive; checksum body full[1:n)',
    training=names[:6],evaluation=names[6:],preexposed=True,plants=plants,
    plant_keys_sha256=digest([(x['r'],x['coefficients'])for x in plants]),datasets=outputs)
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({ds['name']:dict(contradictions=sum(a['status']=='CONTRADICTION'for a in ds['answers']),
    witnesses=[a for a in ds['answers']if a['status']=='COMPATIBLE'])for ds in outputs},indent=2))
