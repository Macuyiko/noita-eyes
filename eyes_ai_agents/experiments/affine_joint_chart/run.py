import hashlib
import itertools
import json
import random
import re
import time
from pathlib import Path
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34),('E1',33,'W1',33,17)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def tables(q):
    if q==3: return [[(a+b)%3 for b in range(3)] for a in range(3)], [[a*b%3 for b in range(3)] for a in range(3)]
    assert q==9
    add=lambda a,b:(a%3+b%3)%3+3*((a//3+b//3)%3)
    mul=lambda a,b:(a%3*(b%3)+2*(a//3)*(b//3))%3+3*((a%3*(b//3)+(a//3)*(b%3))%3)
    return [[add(a,b) for b in range(q)] for a in range(q)],[[mul(a,b) for b in range(q)] for a in range(q)]

def anchors(direct,n):
    adjacency=[set() for _ in range(n)]
    for op in direct:
        for x,y in op.items(): adjacency[x].add(y); adjacency[y].add(x)
    seen=set(); components=[]
    for start in range(n):
        if start in seen: continue
        found={start}; stack=[start]; seen.add(start)
        while stack:
            for y in adjacency[stack.pop()]:
                if y not in seen: seen.add(y); found.add(y); stack.append(y)
        components.append(found)
    main=max(components,key=lambda c:(len(c),-min(c)))
    fixed=sorted(x for x,y in direct[3].items() if x==y and x in main)
    moved=[x for x in sorted(direct[3]) if x in main and direct[3][x] in direct[3] and len({x,direct[3][x],direct[3][direct[3][x]]})==3]
    assert len(main)>2 and len(fixed)>=2 and moved,'missing structural gauge'
    return (fixed[0],fixed[1],moved[0]),components

def stutter_pairs(q):
    add,mul=tables(q); possible=[(a,b) for a in range(1,q) for b in range(q) if not(a==1 and b==0) and a!=2]
    if q==3: return possible
    frob=lambda x:mul[mul[x][x]][x]
    representatives=sorted({min((a,b),(frob(a),frob(b))) for a,b in possible})
    assert len(possible)==62 and len(representatives)==32
    assert all((a,b) in representatives or (frob(a),frob(b)) in representatives for a,b in possible)
    return representatives

def build(direct,q,fixed_chart=None):
    n=q*q+2; add,mul=tables(q); neg=[next(b for b in range(q) if add[a][b]==0) for a in range(q)]
    gauge,components=anchors(direct,n); fixed={x for x,y in direct[3].items() if x==y}
    candidates=[pair for pair in itertools.combinations(range(n),2) if len(fixed-set(pair))<=q and all((x in pair)==(y in pair) for op in direct for x,y in op.items())]
    model=cp_model.CpModel(); chart=[model.new_int_var(0,n-1,f'point{i}') for i in range(n)]; inverse=[model.new_int_var(0,n-1,f'label{i}') for i in range(n)]
    model.add_all_different(chart); model.add_inverse(chart,inverse); model.add(inverse[-2]<inverse[-1]); model.add_allowed_assignments(inverse[-2:],candidates)
    xs=[model.new_int_var(0,q-1,f'x{i}') for i in range(n)]; ys=[model.new_int_var(0,q-1,f'y{i}') for i in range(n)]; grid=[model.new_bool_var(f'grid{i}') for i in range(n)]
    link=[(p,p//q,p%q) for p in range(q*q)]+[(q*q,0,0),(q*q+1,0,0)]
    for i in range(n):
        model.add_allowed_assignments([chart[i],xs[i],ys[i]],link)
        model.add(chart[i]<q*q).only_enforce_if(grid[i]); model.add(chart[i]>=q*q).only_enforce_if(grid[i].Not())
    for component in components:
        if len(component)>2:
            for i in component: model.add(grid[i]==1)
    for i,value in zip(gauge,[0,q,1]): model.add(chart[i]==value)
    for i in fixed: model.add(ys[i]==0)
    if fixed_chart is not None:
        assert sorted(fixed_chart)==list(range(n))
        for var,value in zip(chart,fixed_chart): model.add(var==value)
    serial=0
    def operation(table,left,right):
        nonlocal serial
        out=model.new_int_var(0,q-1,f'op{serial}'); serial+=1
        model.add_allowed_assignments([left,right,out],[(a,b,table[a][b]) for a in range(q) for b in range(q)]); return out
    matrices=[]; swaps=[]
    for j,op in enumerate(direct):
        if j==3:
            aa=model.new_int_var(1,q-1,'stutter_a'); bb=model.new_int_var(0,q-1,'stutter_b'); model.add_allowed_assignments([aa,bb],stutter_pairs(q))
            coefficients=[model.new_constant(1),bb,model.new_constant(0),aa,model.new_constant(0),model.new_constant(0)]
            swap=model.new_bool_var('swap3'); model.add(swap==0)
        else:
            coefficients=[model.new_int_var(0,q-1,f'coef{j}_{i}') for i in range(6)]; aa,bb,cc,dd,tt,uu=coefficients
            first=operation(mul,aa,dd); second=operation(mul,bb,cc); determinant=operation([[add[a][neg[b]] for b in range(q)] for a in range(q)],first,second); model.add(determinant!=0)
            swap=model.new_bool_var(f'swap{j}')
        matrices.append(coefficients); swaps.append(swap); aa,bb,cc,dd,tt,uu=coefficients
        for source,dest in op.items():
            model.add(grid[source]==grid[dest])
            ox=operation(add,operation(add,operation(mul,aa,xs[source]),operation(mul,bb,ys[source])),tt)
            oy=operation(add,operation(add,operation(mul,cc,xs[source]),operation(mul,dd,ys[source])),uu)
            model.add(ox==xs[dest]).only_enforce_if(grid[source]); model.add(oy==ys[dest]).only_enforce_if(grid[source])
            model.add(chart[dest]==chart[source]).only_enforce_if([grid[source].Not(),swap.Not()])
            model.add(chart[dest]+chart[source]==2*q*q+1).only_enforce_if([grid[source].Not(),swap])
    assert not model.validate()
    return model,chart,matrices,swaps,dict(gauge=gauge,component_sizes=sorted(map(len,components),reverse=True),exceptional_pairs=candidates)

def validate(direct,q,chart,matrices,swaps):
    n=q*q+2; assert sorted(chart)==list(range(n)); add,mul=tables(q); neg=[next(b for b in range(q) if add[a][b]==0) for a in range(q)]
    for op,coeff,swap in zip(direct,matrices,swaps):
        a,b,c,d,t,u=coeff; assert add[mul[a][d]][neg[mul[b][c]]]!=0
        for source,dest in op.items():
            p=chart[source]
            if p>=q*q: expected=2*q*q+1-p if swap else p
            else:
                x,y=divmod(p,q); xx=add[add[mul[a][x]][mul[b][y]]][t]; yy=add[add[mul[c][x]][mul[d][y]]][u]; expected=q*xx+yy
            assert chart[dest]==expected

def fit(direct,q,name,seconds=600,fixed_chart=None):
    start=time.monotonic(); model,chart,matrices,swaps,profile=build(direct,q,fixed_chart)
    result=dict(input_sha256=digest(direct),field=q,budget=seconds,workers=16 if q==9 else 1,seed=676,hints=0,profile=profile,
        fixed_chart_sha256=digest(fixed_chart) if fixed_chart is not None else None,model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    solver=cp_model.CpSolver(); solver.parameters.num_workers=result['workers']; solver.parameters.random_seed=676
    solver.parameters.stop_after_first_solution=True; solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start)); solver.parameters.log_search_progress=True; solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w') as log:
        def callback(chunk): log.write(chunk+'\n'); log.flush()
        solver.log_callback=callback; status=solver.solve(model)
    text=(HERE/(name+'.log')).read_text(); phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',text)
    result.update(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,
        search_start_seconds=float(phase[1]) if phase else None,log_sha256=hashlib.sha256((HERE/(name+'.log')).read_bytes()).hexdigest())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        points=[solver.value(v) for v in chart]; transforms=[[solver.value(v) for v in row] for row in matrices]; extra=[solver.value(v) for v in swaps]
        validate(direct,q,points,transforms,extra); result.update(chart=points,matrices=transforms,swaps=extra,witness_sha256=digest([points,transforms,extra]))
    return result

def fixture(seed,q,sizes=None,negative=False):
    rng=random.Random(seed); n=q*q+2; labels=rng.sample(range(n),n); chart=[labels.index(i) for i in range(n)]
    add,mul=tables(q); neg=[next(b for b in range(q) if add[a][b]==0) for a in range(q)]; matrices=[]; swaps=[]; full=[]
    for j in range(4):
        if j==3: coeff=[1,1,0,1 if q==3 else 3,0,0]; swap=0
        elif q==3 and j<2: coeff=[1,0,0,1,1 if j==0 else 0,1 if j==1 else 0]; swap=rng.randrange(2)
        else:
            while True:
                coeff=[rng.randrange(q) for _ in range(6)]; a,b,c,d,t,u=coeff
                if add[mul[a][d]][neg[mul[b][c]]]: break
            swap=rng.randrange(2)
        a,b,c,d,t,u=coeff; op={}
        for label,p in enumerate(chart):
            if p>=q*q: dest=2*q*q+1-p if swap else p
            else:
                x,y=divmod(p,q); dest=q*add[add[mul[a][x]][mul[b][y]]][t]+add[add[mul[c][x]][mul[d][y]]][u]
            op[label]=labels[dest]
        matrices.append(coeff); swaps.append(swap); full.append(op)
    if negative:
        a,b=labels[:2]; full[2]=dict(enumerate(range(n))); full[2][a]=b; full[2][b]=a
    if sizes is None: direct=full
    else:
        direct=[{x:op[x] for x in rng.sample(range(n),size)} for op,size in zip(full[:3],sizes)]
        fixed=[x for x in range(n) if full[3][x]==x]; missing=labels[0]; assert missing in fixed
        start=labels[1]; middle=full[3][start]; end=full[3][middle]; assert len({start,middle,end})==3
        other=next(x for x in rng.sample(range(n),n) if full[3][x]!=x and x not in {start,middle,end} and full[3][x] not in {start,middle,end})
        direct.append({**{x:x for x in fixed if x!=missing},start:middle,middle:end,other:full[3][other]})
    return dict(seed=seed,field=q,chart=chart,matrices=matrices,swaps=swaps,full=full,direct=direct,negative=negative,
        direct_sha256=digest(direct),chart_sha256=digest(chart))

def normalize(source):
    q=source['field']; n=q*q+2; chart=source['chart']; direct=source['direct']; gauge,_=anchors(direct,n); add,mul=tables(q)
    neg=[next(b for b in range(q) if add[a][b]==0) for a in range(q)]
    subtract=lambda a,b:add[a][neg[b]]
    vector=lambda a,b:(subtract(b[0],a[0]),subtract(b[1],a[1]))
    cross=lambda a,b:subtract(mul[a[0]][b[1]],mul[a[1]][b[0]])
    origin=divmod(chart[gauge[0]],q); xaxis=vector(origin,divmod(chart[gauge[1]],q)); yaxis=vector(origin,divmod(chart[gauge[2]],q)); det=cross(xaxis,yaxis)
    inverse=next(a for a in range(1,q) if mul[det][a]==1); points=[None]*n
    for label,p in enumerate(chart):
        if p<q*q:
            v=vector(origin,divmod(p,q)); points[label]=(mul[cross(v,yaxis)][inverse],mul[cross(xaxis,v)][inverse])
    moved=direct[3][gauge[2]]; b,a=points[moved]; pair=(a,b)
    frob=lambda x:mul[mul[x][x]][x]
    if q==9 and pair>(frob(a),frob(b)): points=[(frob(x),frob(y)) if p is not None else None for p in points for x,y in ([p] if p is not None else [(0,0)])]
    result=[q*p[0]+p[1] if p is not None else None for p in points]
    for tag,label in enumerate(sorted(i for i,p in enumerate(result) if p is None)): result[label]=q*q+tag
    assert [result[i] for i in gauge]==[0,q,1]
    moved=result[direct[3][gauge[2]]]; assert (moved%q,moved//q) in stutter_pairs(q)
    return result

def oracle3(direct):
    gauge,components=anchors(direct,11); main=max(components,key=len); assert len(main)==9
    extra=sorted(set(range(11))-main); remaining=sorted(main-set(gauge)); available=sorted(set(range(9))-{0,3,1}); count=0
    for assignment in itertools.permutations(available):
        chart=[None]*11
        for i,value in zip(gauge,[0,3,1]): chart[i]=value
        for i,value in zip(remaining,assignment): chart[i]=value
        for i,value in zip(extra,[9,10]): chart[i]=value
        inverse={p:i for i,p in enumerate(chart)}; okay=True
        for op in direct:
            t,u=divmod(chart[op[inverse[0]]],3); x1,y1=divmod(chart[op[inverse[3]]],3); x2,y2=divmod(chart[op[inverse[1]]],3)
            a,b,c,d=(x1-t)%3,(x2-t)%3,(y1-u)%3,(y2-u)%3
            if (a*d-b*c)%3==0: okay=False; break
            for source in main:
                x,y=divmod(chart[source],3)
                if chart[op[source]]!=3*((a*x+b*y+t)%3)+(c*x+d*y+u)%3: okay=False; break
            if not okay: break
        count+=okay
    return count

def preflight():
    out=[]
    for i in range(8):
        source=fixture(676100+i,3,negative=i>=4); count=oracle3(source['direct']); r=fit(source['direct'],3,f'tiny{i}',seconds=10)
        assert ('chart' in r)==bool(count) and r['status']!='UNKNOWN'
        out.append(dict(source=source,valid_gauge_charts=count,enumerated_charts=720,result=r))
    return out

def main():
    small=preflight(); save('preflight.json',small); print('8 exact F3-chart oracles PASS',flush=True)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert sum(map(len,rows.values()))==1036; direct=[]
    for a,u,b,v,l in WINDOWS:
        pairs=list(zip(rows[a][u+1:u+l],rows[b][v+1:v+l])); op=dict(pairs); assert len(op)==len(set(op.values())) and all(op[x]==y for x,y in pairs); direct.append(op)
    source=fixture(676000,9,[len(op) for op in direct[:3]]); save('source.json',source)
    normalized=normalize(source); save('normalized_source.json',normalized)
    pinned=fit(source['direct'],9,'source_pinned',seconds=10,fixed_chart=normalized); save('pinned.json',pinned); print('pinned diagnostic',pinned['status'],pinned['seconds'],flush=True)
    blind=target=None; gate=False
    if 'chart' in pinned:
        blind=fit(source['direct'],9,'source',seconds=600); save('source_fit.json',blind); gate='chart' in blind; print('blind source',blind['status'],blind['seconds'],flush=True)
        if gate:
            target=fit(direct,9,'target',seconds=600); save('target.json',target); print('target',target['status'],target['seconds'],flush=True)
    paths=[ROOT/'data/corpus.json',HERE/'PLAN.md',Path(__file__),HERE/'preflight.json',HERE/'source.json',HERE/'normalized_source.json',HERE/'pinned.json']+sorted(HERE.glob('*.log'))
    if blind is not None: paths.append(HERE/'source_fit.json')
    if target is not None: paths.append(HERE/'target.json')
    save('result.json',dict(source_gate=gate,target_admitted=target is not None,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))

if __name__=='__main__': main()
