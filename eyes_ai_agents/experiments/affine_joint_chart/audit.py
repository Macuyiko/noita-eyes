import hashlib
import itertools
import json
import random
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]
def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def integer_maps(maps): return [{int(x):y for x,y in op.items()} for op in maps]

def arithmetic(q):
    def plus(a,b):
        if q==3: return (a+b)%3
        return (a%3+b%3)%3+3*((a//3+b//3)%3)
    def times(a,b):
        if q==3: return a*b%3
        a0,a1=a%3,a//3; b0,b1=b%3,b//3
        polynomial=[a0*b0,a0*b1+a1*b0,a1*b1]
        return (polynomial[0]+2*polynomial[2])%3+3*(polynomial[1]%3)
    negative=lambda a:next(b for b in range(q) if plus(a,b)==0)
    minus=lambda a,b:plus(a,negative(b))
    return plus,times,minus

def structure(direct,n):
    graph={x:set() for x in range(n)}
    for op in direct:
        for x,y in op.items(): graph[x].add(y); graph[y].add(x)
    components=[]; remaining=set(range(n))
    while remaining:
        start=min(remaining); found={start}; queue=[start]
        while queue:
            for x in graph[queue.pop()]:
                if x not in found: found.add(x); queue.append(x)
        components.append(found); remaining-=found
    largest=sorted(components,key=lambda c:(-len(c),min(c)))[0]
    fixed=sorted(x for x,y in direct[3].items() if x==y and x in largest)
    starts=[]
    for x in sorted(largest):
        if x in direct[3] and direct[3][x] in direct[3]:
            if len({x,direct[3][x],direct[3][direct[3][x]]})==3: starts.append(x)
    return (fixed[0],fixed[1],starts[0]),components

def field_gauges():
    plus,mul,minus=arithmetic(9); cube=lambda x:mul(mul(x,x),x)
    pairs={(a,b) for a in range(1,9) for b in range(9) if a!=2 and (a,b)!=(1,0)}
    orbits=[]; unassigned=pairs.copy()
    while unassigned:
        pair=min(unassigned); orbit={pair,(cube(pair[0]),cube(pair[1]))}; assert orbit<=pairs
        orbits.append(orbit); unassigned-=orbit
    assert len(pairs)==62 and len(orbits)==32
    return {min(orbit) for orbit in orbits}

def replay(direct,q,chart,matrices,swaps):
    n=q*q+2; assert sorted(chart)==list(range(n)); plus,mul,minus=arithmetic(q)
    for op,coeff,swap in zip(direct,matrices,swaps):
        a,b,c,d,t,u=coeff; assert all(0<=x<q for x in coeff) and minus(mul(a,d),mul(b,c))!=0 and swap in [0,1]
        for source,dest in op.items():
            code=chart[source]
            if code>=q*q: expected=2*q*q+1-code if swap else code
            else:
                x,y=divmod(code,q); xx=plus(plus(mul(a,x),mul(b,y)),t); yy=plus(plus(mul(c,x),mul(d,y)),u); expected=q*xx+yy
            assert chart[dest]==expected

def recovered_matrices(direct,q,chart):
    plus,mul,minus=arithmetic(q); points={i:divmod(p,q) for i,p in enumerate(chart) if p<q*q}; extra=set(range(len(chart)))-set(points); out=[]; swaps=[]
    cross=lambda a,b:minus(mul(a[0],b[1]),mul(a[1],b[0]))
    vector=lambda a,b:(minus(b[0],a[0]),minus(b[1],a[1]))
    for op in direct:
        domain=sorted(set(op)&set(points)); origin=domain[0]; first=domain[1]
        second=next(x for x in domain if cross(vector(points[origin],points[first]),vector(points[origin],points[x])))
        p,r=vector(points[origin],points[first]),vector(points[origin],points[second]); u,v=vector(points[op[origin]],points[op[first]]),vector(points[op[origin]],points[op[second]])
        det=cross(p,r); inv=next(x for x in range(1,q) if mul(det,x)==1)
        # Images of the two coordinate basis vectors under the linear part.
        def linear(w):
            alpha=mul(cross(w,r),inv); beta=mul(cross(p,w),inv)
            return tuple(plus(mul(alpha,u[i]),mul(beta,v[i])) for i in range(2))
        col0=linear((1,0)); col1=linear((0,1)); image=linear(points[origin]); target=points[op[origin]]
        coeff=[col0[0],col1[0],col0[1],col1[1],minus(target[0],image[0]),minus(target[1],image[1])]
        bits={chart[x]!=chart[y] for x,y in op.items() if x in extra}; assert len(bits)<=1
        swaps.append(int(next(iter(bits))) if bits else 0); out.append(coeff)
    replay(direct,q,chart,out,swaps); return out,swaps

def source_check(source):
    seed,q=source['seed'],source['field']; n=q*q+2; rng=random.Random(seed); labels=rng.sample(range(n),n); chart=[labels.index(i) for i in range(n)]
    assert chart==source['chart'] and digest(chart)==source['chart_sha256']; plus,mul,minus=arithmetic(q); coeffs=[]; swaps=[]
    for j in range(4):
        if j==3: coeff=[1,1,0,1 if q==3 else 3,0,0]; swap=0
        elif q==3 and j<2: coeff=[1,0,0,1,int(j==0),int(j==1)]; swap=rng.randrange(2)
        else:
            while True:
                coeff=[rng.randrange(q) for _ in range(6)]
                if minus(mul(coeff[0],coeff[3]),mul(coeff[1],coeff[2])): break
            swap=rng.randrange(2)
        coeffs.append(coeff); swaps.append(swap)
    assert coeffs==source['matrices'] and swaps==source['swaps']; full=integer_maps(source['full']); direct=integer_maps(source['direct'])
    for j in range(4):
        if source['negative'] and j==2:
            expected=dict(enumerate(range(n))); a,b=labels[:2]; expected[a]=b; expected[b]=a; assert expected==full[j]
        else: replay([full[j]],q,chart,[coeffs[j]],[swaps[j]])
    if q==9:
        expected=[]
        for j in range(3): expected.append({x:full[j][x] for x in rng.sample(range(n),len(direct[j]))})
        fixed={x for x in range(n) if full[3][x]==x}; start=labels[1]; middle=full[3][start]; end=full[3][middle]
        other=next(x for x in rng.sample(range(n),n) if full[3][x]!=x and x not in {start,middle,end} and full[3][x] not in {start,middle,end})
        expected.append({**{x:x for x in fixed if x!=labels[0]},start:middle,middle:end,other:full[3][other]}); assert expected==direct
    else: assert direct==full
    assert digest(direct)==source['direct_sha256']; return direct

def normalized(source,direct):
    q=source['field']; plus,mul,minus=arithmetic(q); gauge,_=structure(direct,q*q+2); old=source['chart']; points={i:divmod(p,q) for i,p in enumerate(old) if p<q*q}
    origin=points[gauge[0]]; vec=lambda p:(minus(p[0],origin[0]),minus(p[1],origin[1])); p,r=vec(points[gauge[1]]),vec(points[gauge[2]])
    cross=lambda a,b:minus(mul(a[0],b[1]),mul(a[1],b[0])); inv=next(v for v in range(1,q) if mul(cross(p,r),v)==1)
    new={i:(mul(cross(vec(point),r),inv),mul(cross(p,vec(point)),inv)) for i,point in points.items()}
    moved=new[direct[3][gauge[2]]]; pair=(moved[1],moved[0]); cube=lambda x:mul(mul(x,x),x)
    if q==9 and pair>(cube(pair[0]),cube(pair[1])): new={i:(cube(x),cube(y)) for i,(x,y) in new.items()}
    chart=[None]*len(old)
    for i,(x,y) in new.items(): chart[i]=q*x+y
    for tag,label in enumerate(sorted(set(range(len(old)))-set(new))): chart[label]=q*q+tag
    return chart

def chart_oracle(direct):
    gauge,components=structure(direct,11); main=max(components,key=len); assert len(main)==9; extras=sorted(set(range(11))-main); count=0
    remainder=sorted(main-set(gauge)); values=set(range(9))-{0,3,1}
    for placement in itertools.permutations(sorted(values)):
        chart=[None]*11
        for i,v in zip(gauge,[0,3,1]): chart[i]=v
        for i,v in zip(remainder,placement): chart[i]=v
        for i,v in zip(extras,[9,10]): chart[i]=v
        try: recovered_matrices(direct,3,chart)
        except (AssertionError,StopIteration): continue
        count+=1
    return count

def check_result(direct,q,result,name):
    assert result['input_sha256']==digest(direct) and result['field']==q and result['hints']==0 and result['seed']==676
    assert result['workers']==(16 if q==9 else 1)
    log=(HERE/(name+'.log')).read_bytes(); assert hashlib.sha256(log).hexdigest()==result['log_sha256']
    phase=re.search(rb'Starting search at ([0-9.]+)s with ([0-9]+) workers',log)
    assert result['search_start_seconds']==(float(phase[1]) if phase else None)
    if 'chart' in result:
        chart=result['chart']; matrices=result['matrices']; swaps=result['swaps']; replay(direct,q,chart,matrices,swaps)
        gauge,components=structure(direct,q*q+2); assert [chart[i] for i in gauge]==[0,q,1]
        extras=sorted(i for i,p in enumerate(chart) if p>=q*q); assert chart[extras[0]]==q*q and chart[extras[1]]==q*q+1
        a,b,c,d,t,u=matrices[3]; assert (a,c,t,u)==(1,0,0,0) and swaps[3]==0
        if q==9: assert (d,b) in field_gauges()
        else: assert (d,b) in [(1,1),(1,2)]
        assert digest([chart,matrices,swaps])==result['witness_sha256']

def main():
    receipt=json.loads((HERE/'result.json').read_bytes())
    for path,h in receipt['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    reps=field_gauges(); cases=json.loads((HERE/'preflight.json').read_bytes()); total=0
    for j,case in enumerate(cases):
        direct=source_check(case['source']); count=chart_oracle(direct); total+=720
        assert count==case['valid_gauge_charts'] and ('chart' in case['result'])==bool(count)
        check_result(direct,3,case['result'],f'tiny{j}')
    print('independent720-chart oracles PASS',flush=True)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert len(rows)==9 and sum(map(len,rows.values()))==1036; actual=[]
    for a,u,b,v,l in WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); mapping=dict(pairs)
        assert all(mapping[x]==y for x,y in pairs) and len(mapping)==len(set(mapping.values())); actual.append(mapping)
    source=json.loads((HERE/'source.json').read_bytes()); direct=source_check(source); truth=normalized(source,direct)
    assert [len(op) for op in direct[:3]]==[len(op) for op in actual[:3]]
    assert truth==json.loads((HERE/'normalized_source.json').read_bytes())
    pinned=json.loads((HERE/'pinned.json').read_bytes()); check_result(direct,9,pinned,'source_pinned')
    assert pinned['fixed_chart_sha256']==digest(truth) and pinned['chart']==truth
    gate=False; source_fit=None; target=None
    if (HERE/'source_fit.json').exists():
        source_fit=json.loads((HERE/'source_fit.json').read_bytes()); check_result(direct,9,source_fit,'source'); assert source_fit['fixed_chart_sha256'] is None
        gate='chart' in source_fit
    assert receipt['source_gate']==gate and receipt['target_admitted']==gate and (HERE/'target.json').exists()==gate
    if gate:
        target=json.loads((HERE/'target.json').read_bytes()); check_result(actual,9,target,'target'); assert target['fixed_chart_sha256'] is None
    out=dict(status='PASS',tiny_cases=len(cases),gauge_chart_candidates=total,frobenius_representatives=len(reps),pinned_diagnostic=pinned['status'],
        source_status=source_fit['status'] if source_fit else None,source_gate=gate,target_status=target['status'] if target else None,
        actual_map_sizes=list(map(len,actual)),compatibility_only_not_cipher_or_plaintext=True,
        receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
