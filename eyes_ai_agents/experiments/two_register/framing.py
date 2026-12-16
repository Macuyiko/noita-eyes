import importlib.util
import json
import random
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('register_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def decode(rows,key):
    return {p:codes[1:] for p,codes in core.decode(rows,key).items()}

def scan(rows,truth=None):
    coordinates,matrix=core.cells(rows)
    keep=[i for i,(_,t) in enumerate(coordinates) if t>=3]
    coordinates=[coordinates[i] for i in keep]
    matrix=matrix[keep]
    violations=core.enumerate_keys(matrix).tolist()
    survivors=[core.KEYS[j] for j,t in enumerate(violations) if t<0]
    out=dict(keys=len(core.KEYS),survivors=survivors,coordinates=coordinates,
             violation_histogram=sorted(Counter(violations).items()),
             violations_sha256=sha256(core.np.asarray(violations,dtype='<i2').tobytes()).hexdigest())
    if survivors:
        candidates=[]
        for key in survivors:
            decoded=decode(rows,key)
            support={v for p,row in rows.items() for v in decoded[p][:2*len(row)//3-3]}
            candidates.append((len(support),key,decoded))
        count,key,decoded=min(candidates,key=lambda x:(x[0],x[1]))
        out.update(selected=key,prefix_support=count,decoded=decoded)
        if truth is not None:
            suffix=[(decoded[p][t-3],truth[p][t-3]) for p,row in rows.items() for t in range(2*len(row)//3,len(row))]
            correct=sum(a==b for a,b in suffix)
            out.update(suffix_correct=correct,suffix_size=len(suffix),gate=10*correct>=9*len(suffix))
    else:
        out['gate']=False if truth is not None else None
    return out

def plant(seed,shape):
    rng=random.Random(seed)
    key=rng.choice(core.KEYS);r,a,b=key
    active=rng.sample(range(83),37)
    rows={};plain={}
    for p,model in shape.items():
        row=[rng.randrange(83),rng.randrange(83),rng.randrange(83)];codes=[]
        for _ in range(len(model)-3):
            code=rng.choice(active);codes.append(code)
            row.append((r*row[-2]+a*row[-1]**2+b*row[-1]+code)%83)
        rows[p]=row;plain[p]=codes
    assert decode(rows,key)==plain
    return dict(seed=seed,key=key,active=active,rows=rows,plain=plain,fit=scan(rows,plain))

def main():
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    plants=[]
    for i in range(3):
        p=plant(616100+i,rows);plants.append(p)
        print('external plant',i,p['fit'].get('suffix_correct'),p['fit'].get('suffix_size'),flush=True)
        if not p['fit']['gate']:
            break
    gate=len(plants)==3 and all(p['fit']['gate'] for p in plants)
    permutation=list(range(83));random.Random(616555).shuffle(permutation)
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    results={name:scan(data) for name,data in [('actual',rows),('control',control)]} if gate else {}
    for name,fit in results.items():
        print('external',name,'survivors',len(fit['survivors']),flush=True)
    paths=[source,HERE/'run.py',HERE/'PLAN.md',HERE/'FRAMING_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
             framing='raw0 external; raw1/raw2 primers; payload raw3',plants=plants,
             gate=gate,control_permutation=permutation,results=results)
    (HERE/'framing.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
