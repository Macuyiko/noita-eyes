"""N679 independent audit. Standard library only; never imports producer/JIT."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import time
import bits

HERE=Path(__file__).resolve().parent; ROOT=HERE.parent.parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name): return json.loads((HERE/name).read_text(encoding='utf-8'))

def space(initial,n):
    out={(0,)*n}
    for row in initial:
        out={tuple((a+c*b)%3 for a,b in zip(old,row)) for old in out for c in range(3)}
    return out

def collision(space,n):
    for i in range(n):
        for j in range(i+1,n):
            unit=tuple((int(k==i)-int(k==j))%3 for k in range(n))
            if unit in space: return [i,j]
    return [-1,-1]

def tiny_truth(initial,maps):
    n=len(maps[0]); current=space(initial,n); history=[round_rank(current)]
    pair=collision(current,n)
    if pair[0]>=0: return current,history,pair
    for _ in range(n+1):
        old=len(current)
        for m in maps:
            images=[]
            for r in current:
                if any(r[j] and d<0 for j,d in enumerate(m)): continue
                v=[0]*n
                for j,d in enumerate(m):
                    if d>=0: v[d]=r[j]
                images.append(v)
            # This intentionally enumerates all vectors, not a domain nullspace.
            for v in images:
                if tuple(v) not in current:
                    current={tuple((x+c*y)%3 for x,y in zip(r,v)) for r in current for c in range(3)}
            pair=collision(current,n)
            if pair[0]>=0: return current,history+[round_rank(current)],pair
        history.append(round_rank(current))
        if len(current)==old: return current,history,[-1,-1]
    raise AssertionError('finite rank')

def round_rank(space):
    size=len(space); rank=0
    while size>1:
        assert size%3==0; size//=3; rank+=1
    return rank

def reconstruct():
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    assert [len(corpus['full'][name]) for name in corpus['names']]==[99,103,118,102,137,124,119,120,114]
    rows=corpus['full']; direct=[]
    for left,start,end,right,other in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        pairs=[(rows[left][i],rows[right][other+i-start]) for i in range(start,end)]
        m={}
        for a,b in pairs:
            assert a not in m or m[a]==b; m[a]=b
        assert len(m)==len(set(m.values())); direct.append(m)
    adjacency={i:set() for i in range(83)}
    for m in direct:
        for a,b in m.items(): adjacency[a].add(b); adjacency[b].add(a)
    labels={13}; queue=[13]
    while queue:
        for b in adjacency[queue.pop()]-labels: labels.add(b); queue.append(b)
    labels=sorted(labels); assert len(labels)==68
    fixed=sorted(x for x,y in direct[3].items() if x==y and x in labels)
    assert fixed==[13,19,21,42,44,47,49,70]
    assert any(x!=y for x,y in direct[3].items())
    return labels,fixed,arrays(direct,labels),direct

def arrays(direct,labels):
    inverse=[{b:a for a,b in m.items()} for m in direct]
    return [[labels.index(m[x]) if x in m and m[x] in labels else -1 for x in labels] for m in direct+inverse]

def enumerate_spaces():
    # Deduplicate row spaces directly instead of using producer's six-element orbit.
    spaces={}; counts={}
    for tail in itertools.permutations(range(2,9),6):
        layout=[0,1]+list(tail)
        k=bits.kernel([[1]*8,[x%3 for x in layout],[x//3 for x in layout]],8)
        key=tuple(k); counts[key]=counts.get(key,0)+1
        if key not in spaces: spaces[key]=layout
    assert len(spaces)==840 and set(counts.values())=={6}
    # AGL(2,3) is transitive on ordered distinct pairs; its pointwise stabilizer
    # of the normalized pair has order six and acts freely on eight points.
    assert 9*8*6==432 and 362880//432==840
    return spaces

def embedding(relations,fixed,labels):
    out=[]
    for row in relations:
        full=[0]*len(labels)
        for x,v in zip(fixed,row): full[labels.index(x)]=v
        out.append(full)
    return out

def compare(initial,maps,result):
    b,h,p=bits.closure(initial,maps)
    assert (b,h,p)==(result['basis'],result['history'],result['collision'])
    assert len(b)==result['rank'] and result['status']==('COLLISION' if p[0]>=0 else 'FIXED_POINT')
    return b

def plus(x,y): return ((x%3+y%3)%3)+3*((x//3+y//3)%3)
def minus(x): return (-x%3)+3*(-(x//3)%3)
def times(x,y): return ((x%3*(y%3)+2*(x//3)*(y//3))%3)+3*((x%3*(y//3)+(x//3)*(y%3))%3)
def subtract(x,y): return plus(x,minus(y))
def affine_fixture(m,point,extras):
    assert all((x in extras)==(y in extras) for x,y in m.items())
    grid={x:y for x,y in m.items() if x not in extras}
    for triple in itertools.combinations(grid,3):
        p,q,r=[point[x] for x in triple]
        v=[subtract(q[j],p[j]) for j in range(2)]; w=[subtract(r[j],p[j]) for j in range(2)]
        det=subtract(times(v[0],w[1]),times(v[1],w[0]))
        if det: break
    else: raise AssertionError('no noncollinear fixture anchors')
    inv=next(x for x in range(1,9) if times(x,det)==1)
    images=[point[grid[x]] for x in triple]
    for x,y in grid.items():
        z=[subtract(point[x][j],p[j]) for j in range(2)]
        a=times(subtract(times(z[0],w[1]),times(z[1],w[0])),inv)
        b=times(subtract(times(v[0],z[1]),times(v[1],z[0])),inv)
        expected=[plus(images[0][j],plus(times(a,subtract(images[1][j],images[0][j])),times(b,subtract(images[2][j],images[0][j])))) for j in range(2)]
        assert expected==point[y]
    # The three images must span the plane, proving the recovered affine map invertible.
    v=[subtract(images[1][j],images[0][j]) for j in range(2)]
    w=[subtract(images[2][j],images[0][j]) for j in range(2)]
    assert subtract(times(v[0],w[1]),times(v[1],w[0]))

def main():
    start=time.perf_counter(); summary=read('result.json'); pre=read('preflight.json')
    for name,digest in summary['hashes'].items(): assert sha(ROOT/name)==digest,name
    structures=enumerate_spaces(); assert len(pre['structures'])==840
    seen=set()
    for item in pre['structures']:
        key=tuple(bits.kernel([[1]*8,[x%3 for x in item['layout']],[x//3 for x in item['layout']]],8))
        assert item['layout']==structures[key]
        assert [bits.unpack(r,8) for r in key]==item['relations']
        assert key not in seen; seen.add(key)
    assert seen==set(structures)
    for case in pre['tiny']:
        b=compare(case['initial'],case['maps'],case['result'])
        span,h,p=tiny_truth(case['initial'],case['maps'])
        assert space(b,len(case['maps'][0]))==span
        assert (h,p)==(case['result']['history'],case['result']['collision'])
    neg=pre['negative']; compare(pre['structures'][0]['relations'],neg['maps'],neg['result'])
    assert neg['result']['status']=='COLLISION'
    sources=json.loads((ROOT/'experiments/affine_axis_completion/controls.json').read_text())
    assert len(sources)==len(pre['controls'])==8
    for source,control in zip(sources,pre['controls']):
        assert source['seed']==control['seed']
        point={int(k):v for k,v in source['point'].items()}; labels=sorted(point)
        assert len(labels)==81 and len(set(map(tuple,point.values())))==81
        fixed=sorted(source['axis'])[:8]; assert (fixed,labels)==(control['fixed'],control['labels'])
        direct=[{int(k):v for k,v in m.items()} for m in source['direct']]
        for m in direct: affine_fixture(m,point,source['extras'])
        coords=[[1]*8]+[[point[x][j//2]//(3**(j%2))%3 for x in fixed] for j in range(4)]
        rel=[bits.unpack(r,8) for r in bits.kernel(coords,8)]
        assert rel==pre['structures'][control['structure']]['relations']
        b=compare(embedding(rel,fixed,labels),arrays(direct,labels),control['result'])
        allcoords=[[1]+[point[x][0]%3,point[x][0]//3,point[x][1]%3,point[x][1]//3] for x in labels]
        assert all(sum(row[i]*allcoords[i][j] for i in range(81))%3==0 for row in b for j in range(5))
        assert control['result']['status']=='FIXED_POINT'
    labels,fixed,maps,direct=reconstruct()
    assert (labels,fixed,maps)==(summary['labels'],summary['fixed'],summary['maps'])
    assert [{int(k):v for k,v in m.items()} for m in summary['direct']]==direct
    with gzip.open(HERE/'target.jsonl.gz','rt',encoding='utf-8') as stream: cases=[json.loads(line) for line in stream]
    assert len(cases)==summary['completed']; counts={}; ranks={}; rejected=[]
    for i,case in enumerate(cases):
        assert case['index']==i and case['layout']==pre['structures'][i]['layout']
        b=compare(embedding(pre['structures'][i]['relations'],fixed,labels),maps,case)
        assert all(sum(row)%3==0 for row in b)
        counts[case['status']]=counts.get(case['status'],0)+1
        ranks[str(len(b))]=ranks.get(str(len(b)),0)+1
        if case['status']=='COLLISION':
            rejected.append(dict(index=i,layout=case['layout'],forced_equal=[labels[j] for j in case['collision']],rank=len(b)))
    assert summary['collisions']==counts.get('COLLISION',0)
    assert summary['fixed_points']==counts.get('FIXED_POINT',0)
    assert summary['rank_counts']==ranks and summary['unknown']==840-len(cases)
    output=dict(status='PASS',seconds=time.perf_counter()-start,structures=840,normalized_placements=5040,
                tiny_full_vector_oracles=len(pre['tiny']),affine_positive_fixtures=len(sources),
                completed=len(cases),counts=counts,rank_counts=ranks,rejected=rejected,
                result_sha256=sha(HERE/'result.json'),audit_code_sha256=sha(HERE/'audit.py'),bits_code_sha256=sha(HERE/'bits.py'))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in output.items() if k!='rejected'}),flush=True)

if __name__=='__main__': main()
