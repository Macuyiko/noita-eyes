"""N679, finite exhaustive fixed-plane dependency test. See PLAN.md."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
import numpy as np
import numba

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
spec = importlib.util.spec_from_file_location('native_relations', ROOT / 'experiments/affine_relation_closure/algebra.py')
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
WINDOWS = [('E2',39,'E2',74,32), ('E4',57,'E5',58,33),
           ('E4',68,'W4',71,34), ('E1',33,'W1',33,17)]
FIXED = [13,19,21,42,44,47,49,70]

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(name, data): (HERE / name).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')

def kernel(matrix):
    matrix = np.array(matrix, dtype=np.int64); n = matrix.shape[1]
    reduced = A.rref(matrix)
    pivots = [next(j for j, v in enumerate(row) if v) for row in reduced]
    result = []
    for free in range(n):
        if free in pivots: continue
        row = np.zeros(n, np.int64); row[free] = 1
        for p, old in zip(pivots, reduced): row[p] = -old[free] % 3
        result.append(row)
    return A.rref(np.array(result, dtype=np.int64))

def structures():
    result = []
    for tail in itertools.permutations(range(2,9), 6):
        layout = (0,1) + tail
        orbit = [tuple(((c%3 + u*(c//3))%3) + 3*((v*(c//3))%3) for c in layout)
                 for u in range(3) for v in (1,2)]
        if layout != min(orbit): continue
        matrix = [[1]*8, [c%3 for c in layout], [c//3 for c in layout]]
        basis = kernel(matrix)
        assert len(basis) == 5
        result.append(dict(layout=list(layout), relations=basis.tolist()))
    assert len(result) == 840
    assert len({json.dumps(r['relations']) for r in result}) == 840
    return result

def extract():
    corpus = json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    rows = corpus['full']; assert sum(map(len, rows.values())) == 1036
    direct = []
    for a,s,b,t,length in WINDOWS:
        pairs = list(zip(rows[a][s+1:s+length], rows[b][t+1:t+length]))
        mapping = dict(pairs)
        assert all(mapping[x] == y for x,y in pairs)
        assert len(set(mapping.values())) == len(mapping)
        direct.append(mapping)
    ops = direct + [{v:k for k,v in m.items()} for m in direct]
    component = {FIXED[0]}
    while True:
        new = component | {m[x] for m in ops for x in component if x in m}
        if new == component: break
        component = new
    labels = sorted(component); assert len(labels) == 68 and set(FIXED) <= component
    return labels, arrays(direct, labels), direct

def arrays(direct, labels):
    index = {x:i for i,x in enumerate(labels)}
    return np.array([[index[m[x]] if x in m and m[x] in index else -1 for x in labels]
                     for m in direct + [{v:k for k,v in m.items()} for m in direct]], np.int64)

def embed(relations, fixed, labels):
    out = np.zeros((len(relations),len(labels)), np.int64)
    for k,x in enumerate(fixed): out[:,labels.index(x)] = np.array(relations)[:,k]
    return out

def close(initial, maps):
    b,h,p = A.closure(initial,maps)
    return dict(basis=b.tolist(), history=h.tolist(), collision=list(p), rank=len(b),
                status='COLLISION' if p[0] >= 0 else 'FIXED_POINT')

def fullspan(initial, n):
    space = {(0,)*n}
    for row in initial:
        space = {tuple((v+c*w)%3 for v,w in zip(old,row)) for old in space for c in range(3)}
    return space

def exhaustive(initial, maps):
    n = len(maps[0]); rows = A.rref(initial); history = [len(rows)]
    pair = A.collision(rows)
    if pair[0] >= 0: return close(initial,maps)
    for _ in range(n+1):
        old = len(rows)
        for mapping in maps:
            space = fullspan(rows,n); images=[]
            for row in space:
                if any(row[j] and dest < 0 for j,dest in enumerate(mapping)): continue
                image=[0]*n
                for j,dest in enumerate(mapping):
                    if dest >= 0: image[dest]=row[j]
                images.append(image)
            rows=A.rref(np.array(rows.tolist()+images,np.int64)); pair=A.collision(rows)
            if pair[0]>=0:
                return dict(basis=rows.tolist(),history=history+[len(rows)],collision=list(pair),rank=len(rows),status='COLLISION')
        history.append(len(rows))
        if len(rows)==old:
            return dict(basis=rows.tolist(),history=history,collision=[-1,-1],rank=len(rows),status='FIXED_POINT')
    raise AssertionError('finite closure')

def preflight():
    import bits
    layouts = structures(); rng = random.Random(679000); tiny=[]
    for k in range(24):
        n=3+k%4; maps=[]
        for _ in range(3):
            dest=list(range(n)); rng.shuffle(dest)
            m=[dest[i] if rng.random()<.75 else -1 for i in range(n)]
            inv=[-1]*n
            for i,j in enumerate(m):
                if j>=0: inv[j]=i
            maps.extend([m,inv])
        initial=np.array([[rng.randrange(3) for _ in range(n)] for _ in range(1+k%3)],np.int64)
        native=close(initial,np.array(maps,np.int64)); truth=exhaustive(initial,np.array(maps,np.int64))
        independent=bits.closure(initial.tolist(),maps)
        assert native==truth
        assert independent==(native['basis'],native['history'],native['collision'])
        tiny.append(dict(initial=initial.tolist(),maps=maps,result=native))
    negative_maps=np.array([list(range(1,8))+[0],[1,0,2,3,4,5,6,7]],np.int64)
    negative=close(np.array(layouts[0]['relations'],np.int64),negative_maps)
    assert negative['status']=='COLLISION'
    assert bits.closure(layouts[0]['relations'],negative_maps.tolist())==(negative['basis'],negative['history'],negative['collision'])
    fixtures=json.loads((ROOT/'experiments/affine_axis_completion/controls.json').read_text())
    controls=[]
    for source in fixtures:
        point={int(k):v for k,v in source['point'].items()}
        labels=sorted(point); fixed=sorted(source['axis'])[:8]
        direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
        maps=arrays(direct,labels)
        coords=[[1]*8]+[[((point[x][c//2]//(3**(c%2)))%3) for x in fixed] for c in range(4)]
        rel=kernel(coords); assert len(rel)==5
        match=[i for i,item in enumerate(layouts) if item['relations']==rel.tolist()]; assert len(match)==1
        initial=embed(rel,fixed,labels); result=close(initial,maps)
        assert result['status']=='FIXED_POINT'
        xyz=np.array([[1]+[p[0]%3,p[0]//3,p[1]%3,p[1]//3] for p in [point[x] for x in labels]],np.int64)
        assert not np.any((np.array(result['basis'],np.int64)@xyz)%3)
        assert bits.closure(initial.tolist(),maps.tolist())==(result['basis'],result['history'],result['collision'])
        controls.append(dict(seed=source['seed'],fixed=fixed,structure=match[0],labels=labels,result=result))
    result=dict(status='PASS',numpy=np.__version__,numba=numba.__version__,structures=layouts,tiny=tiny,
                negative=dict(maps=negative_maps.tolist(),result=negative),controls=controls)
    dump('preflight.json',result)
    print(json.dumps(dict(preflight='PASS',structures=len(layouts),tiny=len(tiny),positive=len(controls),negative=negative['status'])),flush=True)

def target():
    pre=json.loads((HERE/'preflight.json').read_text()); assert pre['status']=='PASS'
    layouts=structures(); assert layouts==pre['structures']
    labels,maps,direct=extract()
    # Compile full-size signature before timing.
    close(embed(layouts[0]['relations'],FIXED,labels),maps)
    start=time.perf_counter(); cases=[]
    with gzip.open(HERE/'target.jsonl.gz','wt',encoding='utf-8',newline='\n') as stream:
        for i,layout in enumerate(layouts):
            if time.perf_counter()-start>=600: break
            result=close(embed(layout['relations'],FIXED,labels),maps)
            row=dict(index=i,layout=layout['layout'],**result)
            stream.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n'); cases.append(row)
            if (i+1)%100==0: print(json.dumps(dict(done=i+1,seconds=time.perf_counter()-start,collisions=sum(c['status']=='COLLISION' for c in cases))),flush=True)
    summary=dict(planned=840,completed=len(cases),unknown=840-len(cases),seconds=time.perf_counter()-start,
                 collisions=sum(c['status']=='COLLISION' for c in cases),fixed_points=sum(c['status']=='FIXED_POINT' for c in cases),
                 rank_counts={str(r):sum(c['rank']==r for c in cases) for r in sorted({c['rank'] for c in cases})},
                 labels=labels,fixed=FIXED,maps=maps.tolist(),direct=direct,
                 coordinates='zero-based, header-inclusive, half-open',workers='not CP-SAT',numpy=np.__version__,numba=numba.__version__)
    inputs=[ROOT/'data/corpus.json',Path(A.__file__),ROOT/'experiments/affine_axis_completion/controls.json',HERE/'PLAN.md',HERE/'run.py',HERE/'bits.py',HERE/'preflight.json',HERE/'target.jsonl.gz']
    summary['hashes']={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in inputs}
    dump('result.json',summary); print(json.dumps({k:summary[k] for k in ('completed','unknown','seconds','collisions','fixed_points','rank_counts')}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('phase',choices=['preflight','target']); args=parser.parse_args()
    (preflight if args.phase=='preflight' else target)()
