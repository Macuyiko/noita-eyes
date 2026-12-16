"""N680: independent F3-realified replay; standard library, no producer import."""
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys
import time
import realified as R

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
# Frozen independently implemented raw-map/fixture checks from N679.
sys.path.insert(0,str(ROOT/'experiments/affine_axis_dependencies'))
spec=importlib.util.spec_from_file_location('n679audit',ROOT/'experiments/affine_axis_dependencies/audit.py')
X=importlib.util.module_from_spec(spec);spec.loader.exec_module(X)
sys.path.pop(0)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))

def add(x,y):
    u,v=divmod(x,3);s,t=divmod(y,3)
    return 3*((u+s)%3)+(v+t)%3
def mul(x,y):
    # Polynomial convolution followed by i^2=-1, independent of native tables.
    p=[x%3,x//3];q=[y%3,y//3];product=[0,0,0]
    for j in range(2):
        for k in range(2):product[j+k]+=p[j]*q[k]
    return (product[0]-product[2])%3+3*(product[1]%3)
def frob(x):return mul(mul(x,x),x)
def dot(a,b):
    total=0
    for x,y in zip(a,b):total=add(total,mul(x,y))
    return total

def fullspan(initial,n):
    out={(0,)*n}
    for row in initial:
        if tuple(row) not in out:
            out={tuple(add(x,mul(c,y)) for x,y in zip(r,row)) for r in out for c in range(9)}
    return out

def field_rank(space):
    size=len(space);rank=0
    while size>1:
        assert size%9==0;size//=9;rank+=1
    return rank

def pair(space,n):
    for i in range(n):
        for j in range(i+1,n):
            if tuple((int(k==i)-int(k==j))%3 for k in range(n)) in space:return [i,j]
    return [-1,-1]

def exhaustive(initial,maps):
    n=len(maps[0]);space=fullspan(initial,n);history=[field_rank(space)];p=pair(space,n)
    if p[0]>=0:return space,history,p
    for _ in range(n+1):
        before=len(space)
        for mapping in maps:
            images=[]
            for row in space:
                if any(row[j] and d<0 for j,d in enumerate(mapping)):continue
                image=[0]*n
                for j,d in enumerate(mapping):
                    if d>=0:image[d]=row[j]
                images.append(image)
            for image in images:
                if tuple(image) not in space:
                    space={tuple(add(x,mul(c,y)) for x,y in zip(r,image)) for r in space for c in range(9)}
            p=pair(space,n)
            if p[0]>=0:return space,history+[field_rank(space)],p
        history.append(field_rank(space))
        if before==len(space):return space,history,[-1,-1]
    raise AssertionError('finite rank')

def check(initial,maps,result):
    n=len(maps[0]);basis,h,p=R.closure(initial,maps)
    assert basis==R.canonical(result['basis'],n)
    assert (h,p)==(result['history'],result['collision'])
    assert len(basis)==2*result['rank']
    assert result['status']==('COLLISION' if p[0]>=0 else 'FIXED_POINT')
    return basis

def main():
    start=time.perf_counter();pre=read('preflight.json');summary=read('result.json')
    for name,digest in summary['hashes'].items():assert sha(ROOT/name)==digest,name
    layouts=[];seen=set()
    for tail in itertools.permutations(range(2,9),6):
        placement=(0,1)+tail;other=tuple(frob(c) for c in placement)
        assert other!=placement and tuple(frob(c) for c in other)==placement
        canonical=min(placement,other)
        if canonical not in seen:seen.add(canonical);layouts.append(list(canonical))
    assert len(layouts)==2520
    assert layouts==[x['layout'] for x in pre['structures']]
    structure_spaces=[]
    for s in pre['structures']:
        expected=R.canonical(R.line_kernel(s['layout']),8)
        actual=R.canonical(s['relations'],8)
        assert actual==expected and len(actual)==12
        assert all(dot(row,[1]*8)==0 and dot(row,s['layout'])==0 for row in s['relations'])
        structure_spaces.append(tuple(actual))
    assert len(set(structure_spaces))==2520
    assert len(pre['tiny'])==24
    for k,c in enumerate(pre['tiny']):
        check(c['initial'],c['maps'],c['result'])
        assert c['fullspan_checked']==(k<12)
        if k<12:
            space,h,p=exhaustive(c['initial'],c['maps'])
            assert space==fullspan(c['result']['basis'],len(c['maps'][0]))
            assert (h,p)==(c['result']['history'],c['result']['collision'])
    negative=pre['negative'];check(pre['structures'][0]['relations'],negative['maps'],negative['result'])
    assert negative['result']['status']=='COLLISION'
    sources=json.loads((ROOT/'experiments/affine_axis_completion/controls.json').read_text())
    assert len(sources)==len(pre['controls'])==8
    for source,c in zip(sources,pre['controls']):
        assert source['seed']==c['seed']
        point={int(k):v for k,v in source['point'].items()};labels=sorted(point);fixed=sorted(source['axis'])[:8]
        assert (labels,fixed)==(c['labels'],c['fixed'])
        assert len(labels)==81 and len(set(map(tuple,point.values())))==81
        direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
        for m in direct:X.affine_fixture(m,point,source['extras'])
        # Independently solve the line kernel using either nonconstant coordinate.
        line=next([point[x][j] for x in fixed] for j in range(2) if len({point[x][j] for x in fixed})==8)
        assert R.canonical(R.line_kernel(line),8)==R.canonical(c['relations'],8)
        assert all(dot(row,[1]*8)==0 and all(dot(row,[point[x][j] for x in fixed])==0 for j in range(2)) for row in c['relations'])
        matched=pre['structures'][c['structure']]['relations']
        assert R.canonical(matched,8)==R.canonical(c['relations'],8) or R.canonical([[frob(v) for v in row] for row in matched],8)==R.canonical(c['relations'],8)
        initial=X.embedding(c['relations'],fixed,labels);check(initial,X.arrays(direct,labels),c['result'])
        assert c['result']['status']=='FIXED_POINT'
        assert all(dot(row,[1]*81)==0 and all(dot(row,[point[x][j] for x in labels])==0 for j in range(2)) for row in c['result']['basis'])
    labels,fixed,maps,direct=X.reconstruct()
    assert (labels,fixed,maps)==(summary['labels'],summary['fixed'],summary['maps'])
    with gzip.open(HERE/'target.jsonl.gz','rt',encoding='utf-8') as stream:cases=[json.loads(line) for line in stream]
    assert len(cases)==summary['completed'];counts={};ranks={};pairs={}
    for i,c in enumerate(cases):
        assert c['index']==i and c['layout']==layouts[i]
        check(X.embedding(pre['structures'][i]['relations'],fixed,labels),maps,c)
        assert all(dot(row,[1]*68)==0 for row in c['basis'])
        counts[c['status']]=counts.get(c['status'],0)+1;ranks[str(c['rank'])]=ranks.get(str(c['rank']),0)+1
        if c['status']=='COLLISION':
            collision=','.join(str(labels[j]) for j in c['collision']);pairs[collision]=pairs.get(collision,0)+1
        if (i+1)%600==0:print(json.dumps(dict(audited=i+1,seconds=time.perf_counter()-start)),flush=True)
    assert summary['unknown']==2520-len(cases)
    assert counts.get('COLLISION',0)==summary['collisions'] and counts.get('FIXED_POINT',0)==summary['fixed_points']
    assert ranks==summary['rank_counts']
    # Each intrinsic F3 plane has exactly three F9 line structures up to Frobenius.
    # Check that strengthening the field never rescues an N679 contradiction.
    previous=ROOT/'experiments/affine_axis_dependencies'
    oldpre=json.loads((previous/'preflight.json').read_text())
    plane_index={tuple(R.B.pack(row) for row in item['relations']):i for i,item in enumerate(oldpre['structures'])}
    fibres={i:[] for i in range(840)}
    for c in cases:
        layout=c['layout']
        kernel=tuple(R.B.kernel([[1]*8,[x%3 for x in layout],[x//3 for x in layout]],8))
        fibres[plane_index[kernel]].append(c['status'])
    fibre_counts={str(k):sum(len(v)==3 and v.count('COLLISION')==k for v in fibres.values()) for k in range(4)}
    if len(cases)==2520:
        assert all(len(v)==3 for v in fibres.values())
        with gzip.open(previous/'target.jsonl.gz','rt',encoding='utf-8') as stream:oldcases=[json.loads(line) for line in stream]
        for c in oldcases:
            if c['status']=='COLLISION':assert fibres[c['index']]==['COLLISION']*3
    output=dict(status='PASS',seconds=time.perf_counter()-start,structures=2520,normalized_placements=5040,
                tiny_realified=24,tiny_full_vector_oracles=12,known_affine_fixtures=8,completed=len(cases),counts=counts,
                rank_counts=ranks,forced_pairs=pairs,f3_plane_counts_by_rejected_f9_structures=fibre_counts,result_sha256=sha(HERE/'result.json'),
                audit_code_sha256=sha(HERE/'audit.py'),realifier_sha256=sha(HERE/'realified.py'),
                audit_helpers={p.relative_to(ROOT).as_posix():sha(p) for p in [Path(X.__file__),Path(R.B.__file__),previous/'preflight.json',previous/'target.jsonl.gz']})
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8');print(json.dumps(output),flush=True)

if __name__=='__main__':main()
