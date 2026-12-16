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
import algebra as A
import realified as R

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('frozen_n679',ROOT/'experiments/affine_axis_dependencies/run.py')
X=importlib.util.module_from_spec(spec);spec.loader.exec_module(X)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,data):(HERE/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def structures():
    out=[]
    for tail in itertools.permutations(range(2,9),6):
        layout=(0,1)+tail
        frob=tuple(int(A.MUL[A.MUL[x,x],x]) for x in layout)
        if layout>frob:continue
        assert layout!=frob
        rel=A.kernel(np.array([[1]*8,layout],np.int64))
        assert len(rel)==6
        out.append(dict(layout=list(layout),relations=rel.tolist()))
    assert len(out)==2520 and len({json.dumps(x['relations']) for x in out})==2520
    return out

def close(initial,maps):
    b,h,p=A.closure(initial,maps)
    return dict(basis=b.tolist(),history=h.tolist(),collision=list(p),rank=len(b),status='COLLISION' if p[0]>=0 else 'FIXED_POINT')

def check_real(initial,maps,result):
    b,h,p=R.closure(initial.tolist(),maps.tolist())
    assert b==R.canonical(result['basis'],len(maps[0]))
    assert (h,p)==(result['history'],result['collision'])

def fullspan(initial,n):
    out={(0,)*n}
    for row in initial:
        if tuple(row) in out:continue
        out={tuple(int(A.ADD[a,A.MUL[c,b]]) for a,b in zip(old,row)) for old in out for c in range(9)}
    return out

def oracle(initial,maps):
    n=len(maps[0]);rows=A.rref(initial);history=[len(rows)];pair=A.collision(rows)
    if pair[0]>=0:return fullspan(rows,n),history,list(pair)
    for _ in range(n+1):
        old=len(rows)
        for mapping in maps:
            images=[]
            for row in fullspan(rows,n):
                if any(row[j] and dest<0 for j,dest in enumerate(mapping)):continue
                image=[0]*n
                for j,dest in enumerate(mapping):
                    if dest>=0:image[dest]=row[j]
                images.append(image)
            rows=A.rref(np.array(rows.tolist()+images,np.int64));pair=A.collision(rows)
            if pair[0]>=0:return fullspan(rows,n),history+[len(rows)],list(pair)
        history.append(len(rows))
        if old==len(rows):return fullspan(rows,n),history,[-1,-1]
    raise AssertionError('finite rank')

def preflight():
    structures_list=structures();rng=random.Random(680000);tiny=[]
    # Check field table independently through two-component F3 arithmetic.
    for x in range(9):
        for y in range(9):
            a,b=x%3,x//3;c,d=y%3,y//3
            assert A.ADD[x,y]==(a+c)%3+3*((b+d)%3)
            assert A.MUL[x,y]==(a*c-b*d)%3+3*((a*d+b*c)%3)
    for k in range(24):
        n=2+k%2 if k<12 else 4+k%3;maps=[]
        for _ in range(3):
            dest=list(range(n));rng.shuffle(dest)
            m=[dest[j] if rng.random()<.75 else -1 for j in range(n)]
            inverse=[-1]*n
            for j,d in enumerate(m):
                if d>=0:inverse[d]=j
            maps.extend([m,inverse])
        initial=np.array([[rng.randrange(9) for _ in range(n)] for _ in range(1+k%2)],np.int64)
        native=close(initial,np.array(maps,np.int64));check_real(initial,np.array(maps,np.int64),native)
        if k<12:
            span,h,p=oracle(initial,np.array(maps,np.int64))
            assert span==fullspan(native['basis'],n) and (h,p)==(native['history'],native['collision'])
        tiny.append(dict(initial=initial.tolist(),maps=maps,result=native,fullspan_checked=k<12))
    negative_maps=np.array([list(range(1,8))+[0],[1,0,2,3,4,5,6,7]],np.int64)
    negative_initial=np.array(structures_list[0]['relations'],np.int64)
    negative=close(negative_initial,negative_maps);check_real(negative_initial,negative_maps,negative)
    assert negative['status']=='COLLISION'
    fixtures=json.loads((ROOT/'experiments/affine_axis_completion/controls.json').read_text());controls=[]
    for source in fixtures:
        point={int(k):v for k,v in source['point'].items()};labels=sorted(point);fixed=sorted(source['axis'])[:8]
        direct=[{int(k):v for k,v in m.items()} for m in source['direct']];maps=X.arrays(direct,labels)
        coords=np.array([[1]*8]+[[point[x][j] for x in fixed] for j in range(2)],np.int64)
        rel=A.kernel(coords);assert len(rel)==6
        initial=X.embed(rel,fixed,labels);result=close(initial,maps);check_real(initial,maps,result)
        assert result['status']=='FIXED_POINT'
        for row in result['basis']:
            for j in range(3):
                total=0
                for c,x in zip(row,labels):total=int(A.ADD[total,A.MUL[c,1 if j==0 else point[x][j-1]]])
                assert total==0
        # Truth can be either representative or its global Frobenius transform.
        candidates=[i for i,s in enumerate(structures_list) if s['relations']==rel.tolist() or
                    A.rref(np.array([[A.MUL[A.MUL[c,c],c] for c in row] for row in s['relations']],np.int64)).tolist()==rel.tolist()]
        assert len(candidates)==1
        controls.append(dict(seed=source['seed'],labels=labels,fixed=fixed,structure=candidates[0],relations=rel.tolist(),result=result))
    result=dict(status='PASS',numba=numba.__version__,numpy=np.__version__,structures=structures_list,tiny=tiny,
                negative=dict(maps=negative_maps.tolist(),result=negative),controls=controls)
    dump('preflight.json',result);print(json.dumps(dict(preflight='PASS',structures=2520,tiny=24,fullspan=12,positive=8,negative='COLLISION')),flush=True)

def target():
    pre=json.loads((HERE/'preflight.json').read_text());assert pre['status']=='PASS'
    layouts=structures();assert layouts==pre['structures'];labels,maps,direct=X.extract()
    close(X.embed(layouts[0]['relations'],X.FIXED,labels),maps)
    start=time.perf_counter();cases=[]
    with gzip.open(HERE/'target.jsonl.gz','wt',encoding='utf-8',newline='\n') as stream:
        for i,s in enumerate(layouts):
            if time.perf_counter()-start>=600:break
            result=close(X.embed(s['relations'],X.FIXED,labels),maps)
            row=dict(index=i,layout=s['layout'],**result);cases.append(row)
            stream.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
            if (i+1)%300==0:print(json.dumps(dict(done=i+1,seconds=time.perf_counter()-start,collisions=sum(c['status']=='COLLISION' for c in cases))),flush=True)
    summary=dict(planned=2520,completed=len(cases),unknown=2520-len(cases),seconds=time.perf_counter()-start,
                 collisions=sum(c['status']=='COLLISION' for c in cases),fixed_points=sum(c['status']=='FIXED_POINT' for c in cases),
                 rank_counts={str(r):sum(c['rank']==r for c in cases) for r in sorted({c['rank'] for c in cases})},labels=labels,fixed=X.FIXED,maps=maps.tolist(),
                 coordinates='zero-based, header-inclusive, half-open',numba=numba.__version__,numpy=np.__version__,workers='not CP-SAT')
    inputs=[ROOT/'data/corpus.json',ROOT/'experiments/affine_axis_completion/controls.json',Path(X.__file__),Path(X.A.__file__),Path(R.B.__file__)]+[HERE/name for name in ['PLAN.md','algebra.py','realified.py','run.py','preflight.json','target.jsonl.gz']]
    summary['hashes']={p.relative_to(ROOT).as_posix():sha(p) for p in inputs};dump('result.json',summary)
    print(json.dumps({k:summary[k] for k in ['completed','unknown','seconds','collisions','fixed_points','rank_counts']}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['preflight','target']);args=parser.parse_args()
    (preflight if args.phase=='preflight' else target)()
