import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]

def add(a,b): return (a%3+b%3)%3+3*((a//3+b//3)%3)
def neg(a): return (-a%3)+3*(-(a//3)%3)
def mul(a,b):
    x0,x1=a%3,a//3; y0,y1=b%3,b//3
    coefficients=[x0*y0,x0*y1+x1*y0,x1*y1]
    return (coefficients[0]+2*coefficients[2])%3+3*(coefficients[1]%3)
def sub(a,b): return add(a,neg(b))
def vector(a,b): return sub(b[0],a[0]),sub(b[1],a[1])
def cross(a,b): return sub(mul(a[0],b[1]),mul(a[1],b[0]))

def partition(direct):
    adjacency={v:set() for v in range(83)}
    for op in direct:
        for x,y in op.items(): adjacency[x].add(y); adjacency[y].add(x)
    components=[]; unseen=set(range(83))
    while unseen:
        initial=min(unseen); found={initial}; stack=[initial]
        while stack:
            for w in adjacency[stack.pop()]:
                if w not in found: found.add(w); stack.append(w)
        components.append(found); unseen-=found
    singles=[next(iter(c)) for c in components if len(c)==1]
    pairs=[set(pair) for pair in itertools.combinations(singles,2)]+[c for c in components if len(c)==2]
    fixed={x for x,y in direct[3].items() if x==y}; moved={v for x,y in direct[3].items() if x!=y for v in (x,y)}
    cases=[]
    for extra in sorted(pairs,key=lambda p:sorted(p)):
        grid=fixed-extra
        if len(grid) not in [8,9] or any(x in direct[3] and direct[3][x]!=x for x in extra): continue
        candidates=[None] if len(grid)==9 else sorted(set(range(83))-fixed-extra-moved)
        for ninth in candidates: cases.append(dict(extras=sorted(extra),ninth=ninth,axis=sorted(grid|({ninth} if ninth is not None else set()))))
    return cases

def branch(direct,case):
    extra=set(case['extras']); grid=[{x:y for x,y in op.items() if x not in extra} for op in direct]
    for op in grid: assert all(y not in extra for y in op.values()) and len(set(op.values()))==len(op)
    for point in case['axis']:
        assert point not in extra and (point not in grid[3] or grid[3][point]==point)
        grid[3][point]=point
    assert len(set(grid[3].values()))==len(grid[3])
    return grid+[{y:x for x,y in op.items()} for op in grid]

def replay(record,ops,geometry=None,explicit=False):
    seeds=[set(s) for s in record['seeds']]; directions=record['direction_seeds']; result=record['result']
    if not explicit:
        assert seeds[0]==set(record['case']['axis']) and len(seeds[0])==9
        nonstationary=[(x,y) for x,y in ops[3].items() if x!=y]; candidates=[]
        for x,y in nonstationary:
            current={x,y}; v=y
            while v in ops[3] and ops[3][v] not in current: v=ops[3][v]; current.add(v)
            candidates.append(current)
        expected={frozenset(s) for s in candidates if not any(s<t for t in candidates)}
        assert {frozenset(s) for s in seeds[1:]}==expected
        assert directions==[[1,i] for i in range(2,len(seeds))]
    lines=[]; groups=[]; active=set()
    def equivalent(a,b): return any(a in group and b in group for group in groups)
    def join(a,b):
        overlapping=[g for g in groups if a in g or b in g]; union=set().union(*overlapping)
        for g in overlapping: groups.remove(g)
        groups.append(union)
    def direction(i):
        a,b=sorted(lines[i])[:2]; return vector(geometry[a],geometry[b])
    for event in result['proof']:
        reason=event['reason']
        if event['kind']=='line':
            i=event['line']; points=set(event['points']); assert i==len(lines) and len(points)>=2
            if reason['kind']=='seed': assert points==seeds[reason['seed']]
            elif reason['kind']=='image':
                assert points=={ops[reason['op']][x] for x in lines[reason['parent']] if x in ops[reason['op']]}
            else:
                a,b=reason['parents']; intersection=lines[a]&lines[b]
                assert len(intersection)>=2 or (intersection and equivalent(a,b))
                assert points==lines[a]|lines[b]; active.remove(a); active.remove(b)
            lines.append(points); groups.append({i}); active.add(i)
            if geometry:
                ps=[geometry[x] for x in sorted(points)]; v=vector(ps[0],ps[1])
                assert all(cross(v,vector(ps[0],p))==0 for p in ps)
        else:
            a,b=event['left'],event['right']
            if reason['kind']=='seed': assert [a,b] in directions or [b,a] in directions
            elif reason['kind']=='same_line':
                c=reason['line']; assert lines[a]<=lines[c] and lines[b]<=lines[c]
            else:
                u,v=reason['sources']; x,y=reason['images']; op=ops[reason['op']]
                assert equivalent(u,v) and equivalent(a,x) and equivalent(b,y)
                for source,dest in [(u,x),(v,y)]:
                    image={op[z] for z in lines[source] if z in op}; assert len(image)>=2 and image<=lines[dest]
            if geometry: assert cross(direction(a),direction(b))==0
            join(a,b)
    assert active==set(result['active'])
    if result['status']=='CAPACITY_CONTRADICTION': assert max(map(len,lines))>9
    elif result['status']=='FIXED_POINT':
        assert max(map(len,lines))==result['max_line']<=9
        for a,b in itertools.combinations(active,2):
            assert len(lines[a]&lines[b])<2 and not(lines[a]&lines[b] and equivalent(a,b))
        for op in ops:
            images=[]
            for a in active:
                image={op[x] for x in lines[a] if x in op}
                if len(image)>=2:
                    matches=[b for b in active if image<=lines[b]]; assert matches; images.append((a,matches[0]))
            for (a,b),(c,d) in itertools.combinations(images,2): assert not equivalent(a,c) or equivalent(b,d)
    else: assert result['status']=='UNKNOWN_CAP'
    return len(result['proof'])

def affine_check(op,point,extras):
    domain=[x for x in op if x not in extras]; anchor=domain[0]; origin=point[anchor]; target=point[op[anchor]]
    first=next(x for x in domain if x!=anchor)
    second=next(x for x in domain if cross(vector(origin,point[first]),vector(origin,point[x])))
    v1,v2=vector(origin,point[first]),vector(origin,point[second]); w1,w2=vector(target,point[op[first]]),vector(target,point[op[second]])
    det=cross(v1,v2); inverse=next(a for a in range(1,9) if mul(det,a)==1); assert cross(w1,w2)
    for x in domain:
        v=vector(origin,point[x]); alpha=mul(cross(v,v2),inverse); beta=mul(cross(v1,v),inverse)
        expected=tuple(add(target[i],add(mul(alpha,w1[i]),mul(beta,w2[i]))) for i in range(2))
        assert expected==point[op[x]]

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    controls=json.loads((HERE/'controls.json').read_bytes()); control_steps=0
    for item in controls:
        direct=[{int(x):y for x,y in op.items()} for op in item['direct']]; point={int(x):tuple(p) for x,p in item['point'].items()}; extra=set(item['extras'])
        assert set(point.values())==set(itertools.product(range(9),repeat=2)) and set(point).isdisjoint(extra) and set(point)|extra==set(range(83))
        for op in direct: affine_check(op,point,extra)
        cases=partition(direct); assert len(cases)==item['partition_cases'] and item['trial']['case'] in cases
        assert set(item['trial']['case']['axis'])==set(item['axis'])
        control_steps+=replay(item['trial'],branch(direct,item['trial']['case']),point)
    prior=ROOT/'experiments/affine_line_transport'
    negative=json.loads((prior/'parallel.json').read_bytes())['negative']
    replay(dict(seeds=[list(range(8)),[0,8,9]],direction_seeds=[[0,1]],result=negative),[],explicit=True)
    # The old ten-point line check has a simpler non-parallel certificate.
    old=json.loads((prior/'result.json').read_bytes())['negative']; assert old['status']=='CAPACITY_CONTRADICTION'
    oldsets=[]
    for step in old['proof']:
        if step['kind']=='seed': current=set(step['result']); assert current==set(range(8))
        elif step['kind']=='merge':
            a,b=step['parents']; assert len(oldsets[a]&oldsets[b])>=2; current=oldsets[a]|oldsets[b]
        elif step['kind']=='image':
            mapping={0:0,1:1,2:8,3:9}; assert step['op']==0
            current={mapping[x] for x in oldsets[step['parent']] if x in mapping}
        else: raise AssertionError('unexpected old negative rule')
        assert sorted(current)==step['result']; oldsets.append(current)
    assert max(map(len,oldsets))>9
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert len(rows)==9 and sum(map(len,rows.values()))==1036
    direct=[]
    for a,u,b,v,l in WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); op=dict(pairs)
        assert all(op[x]==y for x,y in pairs) and len(op)==len(set(op.values())); direct.append(op)
    cases=partition(direct); assert cases==json.loads((HERE/'cases.json').read_bytes()) and len(cases)==90
    target=json.loads((HERE/'target.json').read_bytes()); assert [r['case'] for r in target['results']]+target['unstarted']==cases
    total=0; rejected=[]; statuses={}
    for record in target['results']:
        total+=replay(record,branch(direct,record['case'])); status=record['result']['status']; statuses[status]=statuses.get(status,0)+1
        if status=='CAPACITY_CONTRADICTION': rejected.append(record['case'])
    assert statuses==receipt['statuses'] and len(target['unstarted'])==receipt['unstarted']
    possible=[record['case'] for record in target['results'] if record['result']['status']!='CAPACITY_CONTRADICTION']+target['unstarted']
    possible_fixed=set().union(*(set(c['axis'])|set(c['extras']) for c in possible))
    forced_moved=set(range(83))-possible_fixed
    old_moved={z for x,y in direct[3].items() if x!=y for z in (x,y)}
    additional_moved=sorted(forced_moved-old_moved)
    assert additional_moved==[6,16,37,57,62,77]
    out=dict(status='PASS',controls=len(controls),control_proof_records=control_steps,negative_fixtures=2,cases=len(cases),target_proof_records=total,
        statuses=statuses,rejected=rejected,unstarted=len(target['unstarted']),no_embedding_or_key=True,
        additional_model_conditional_nonfixed_labels=additional_moved,surviving_exceptional_pairs=len({tuple(c['extras']) for c in possible}),
        prior_negative_hashes={name:hashlib.sha256((prior/name).read_bytes()).hexdigest() for name in ['parallel.json','result.json']},
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
