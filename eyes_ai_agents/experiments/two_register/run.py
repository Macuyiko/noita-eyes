import json
import random
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
KEYS=[(r,a,b) for r in range(1,83) for a in range(83) for b in range(83)]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def cells(rows):
    coordinates=[(p,t) for p,row in rows.items() for t in range(2,2*len(row)//3)]
    matrix=np.asarray([(rows[p][t],rows[p][t-1],rows[p][t-2]) for p,t in coordinates],dtype=np.int16)
    return coordinates,matrix

@njit
def enumerate_keys(matrix):
    violations=np.full(82*83*83,-1,np.int16)
    index=0
    for r in range(1,83):
        for a in range(83):
            for b in range(83):
                seen=np.zeros(83,np.bool_)
                count=0
                for t in range(len(matrix)):
                    c,y,x=matrix[t]
                    code=(c-r*x-a*y*y-b*y)%83
                    if not seen[code]:
                        seen[code]=True
                        count+=1
                        if count==42:
                            violations[index]=t
                            break
                index+=1
    return violations

def decode(rows,key):
    r,a,b=key
    return {p:[(row[t]-r*row[t-2]-a*row[t-1]**2-b*row[t-1])%83 for t in range(2,len(row))]
            for p,row in rows.items()}

def scan(rows,truth=None):
    coordinates,matrix=cells(rows)
    violations=enumerate_keys(matrix).tolist()
    survivors=[KEYS[j] for j,t in enumerate(violations) if t<0]
    out=dict(keys=len(KEYS),survivors=survivors,coordinates=coordinates,
             violation_histogram=sorted(Counter(violations).items()),
             violations_sha256=sha256(np.asarray(violations,dtype='<i2').tobytes()).hexdigest())
    if survivors:
        candidates=[]
        for key in survivors:
            decoded=decode(rows,key)
            support={v for p,row in rows.items() for v in decoded[p][:2*len(row)//3-2]}
            candidates.append((len(support),key,decoded))
        count,key,decoded=min(candidates,key=lambda x:(x[0],x[1]))
        out.update(selected=key,prefix_support=count,decoded=decoded)
        if truth is not None:
            suffix=[(decoded[p][t-2],truth[p][t-2]) for p,row in rows.items() for t in range(2*len(row)//3,len(row))]
            correct=sum(a==b for a,b in suffix)
            out.update(suffix_correct=correct,suffix_size=len(suffix),gate=10*correct>=9*len(suffix))
    else:
        out['gate']=False if truth is not None else None
    return out

def plant(seed,shape):
    rng=random.Random(seed)
    key=rng.choice(KEYS);r,a,b=key
    active=rng.sample(range(83),37)
    rows={};plain={}
    for p,model in shape.items():
        row=[rng.randrange(83),rng.randrange(83)];codes=[]
        for _ in range(len(model)-2):
            code=rng.choice(active)
            row.append((r*row[-2]+a*row[-1]**2+b*row[-1]+code)%83)
            codes.append(code)
        rows[p]=row;plain[p]=codes
    assert decode(rows,key)==plain
    inverse=pow(r,-1,83)
    for p,row in rows.items():
        for t in range(2,len(row)):
            assert inverse*(row[t]-a*row[t-1]**2-b*row[t-1]-plain[p][t-2])%83==row[t-2]
    fit=scan(rows,plain)
    return dict(seed=seed,key=key,active=active,rows=rows,plain=plain,fit=fit)

def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    plants=[]
    for i in range(3):
        p=plant(616000+i,rows);plants.append(p)
        print('plant',i,p['fit'].get('suffix_correct'),p['fit'].get('suffix_size'),
              'survivors',len(p['fit']['survivors']),flush=True)
        if not p['fit']['gate']:
            break
    gate=len(plants)==3 and all(p['fit']['gate'] for p in plants)
    permutation=list(range(83));random.Random(616555).shuffle(permutation)
    slope=(permutation[1]-permutation[0])%83
    assert any(permutation[i]!=(slope*i+permutation[0])%83 for i in range(83))
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    results={}
    if gate:
        for name,data in [('actual',rows),('control',control)]:
            results[name]=scan(data)
            print(name,'survivors',len(results[name]['survivors']),flush=True)
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in (source,HERE/'PLAN.md',Path(__file__))},
             framing='raw0/raw1 visible primers; payload begins raw2',
             certificate_coordinates='concatenated prefix payload cells, raw lookup explicit',
             plants=plants,gate=gate,control_permutation=permutation,results=results)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
