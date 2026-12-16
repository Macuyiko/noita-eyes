import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import time
from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
spec=importlib.util.spec_from_file_location('frozen_n676',ROOT/'experiments/affine_joint_chart/run.py')
X=importlib.util.module_from_spec(spec);spec.loader.exec_module(X)
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value):(HERE/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')

def build(direct,q,fixed_chart=None):
    n=q*q+2;degree=1 if q==3 else 2;assert q in (3,9)
    active=sorted({x for op in direct for pair in op.items() for x in pair})
    gauge,components=X.anchors(direct,n);fixed={x for x,y in direct[3].items() if x==y}
    candidates=[pair for pair in itertools.combinations(range(n),2) if len(fixed-set(pair))<=q and all((x in pair)==(y in pair) for op in direct for x,y in op.items())]
    assert candidates
    model=cp_model.CpModel();serial=0;product_cache={}
    def field(name,constant=None):
        digits=[model.new_int_var(0,2,name+f'_{j}') if constant is None else model.new_constant(constant//(3**j)%3) for j in range(degree)]
        if degree==1:value=digits[0]
        elif constant is not None:value=model.new_constant(constant)
        else:
            value=model.new_int_var(0,q-1,name);model.add(value==sum((3**j)*v for j,v in enumerate(digits)))
        return value,digits
    def product(a,b):
        nonlocal serial
        key=tuple(sorted((a.index,b.index)))
        if key not in product_cache:
            value=model.new_int_var(0,4,f'product{serial}');serial+=1
            model.add_multiplication_equality(value,[a,b]);product_cache[key]=value
        return product_cache[key]
    def modulo(target,expression,enforcement=None):
        nonlocal serial
        carry=model.new_int_var(-10,10,f'carry{serial}');serial+=1
        constraint=model.add(expression-target==3*carry)
        if enforcement is not None:constraint.only_enforce_if(enforcement)
    def dot2(left,x,right,y,translation,target,enforcement):
        a=left[1];b=right[1];xx=x[1];yy=y[1];t=translation[1];out=target[1]
        if degree==1:
            modulo(out[0],product(a[0],xx[0])+product(b[0],yy[0])+t[0],enforcement)
        else:
            modulo(out[0],product(a[0],xx[0])-product(a[1],xx[1])+product(b[0],yy[0])-product(b[1],yy[1])+t[0],enforcement)
            modulo(out[1],product(a[0],xx[1])+product(a[1],xx[0])+product(b[0],yy[1])+product(b[1],yy[0])+t[1],enforcement)
    def invertible(a,b,c,d):
        det=field('det'+str(len(product_cache)))
        aa,bb,cc,dd=[v[1] for v in (a,b,c,d)]
        if degree==1:
            modulo(det[1][0],product(aa[0],dd[0])-product(bb[0],cc[0]))
        else:
            modulo(det[1][0],product(aa[0],dd[0])-product(aa[1],dd[1])-product(bb[0],cc[0])+product(bb[1],cc[1]))
            modulo(det[1][1],product(aa[0],dd[1])+product(aa[1],dd[0])-product(bb[0],cc[1])-product(bb[1],cc[0]))
        model.add(sum(det[1])>=1)
    selector=model.new_int_var(0,len(candidates)-1,'extra_pair')
    chart={};grid={};xs={};ys={}
    for label in active:
        grid[label]=model.new_bool_var(f'grid{label}')
        model.add_element(selector,[int(label not in pair) for pair in candidates],grid[label])
        tag=model.new_int_var(q*q,q*q+1,f'extra_tag{label}')
        model.add_element(selector,[q*q+int(label==pair[1]) for pair in candidates],tag)
        xs[label]=field(f'x{label}');ys[label]=field(f'y{label}')
        chart[label]=model.new_int_var(0,n-1,f'chart{label}')
        model.add(chart[label]==q*xs[label][0]+ys[label][0]).only_enforce_if(grid[label])
        model.add(chart[label]==tag).only_enforce_if(grid[label].Not())
        model.add(xs[label][0]==0).only_enforce_if(grid[label].Not())
        model.add(ys[label][0]==0).only_enforce_if(grid[label].Not())
        if label in fixed:model.add(ys[label][0]==0)
    model.add_all_different(list(chart.values()))
    for component in components:
        if len(component)>2:
            for label in component:
                if label in grid:model.add(grid[label]==1)
    for label,value in zip(gauge,[0,q,1]):model.add(chart[label]==value)
    if fixed_chart is not None:
        assert sorted(fixed_chart)==list(range(n))
        for label,var in chart.items():model.add(var==fixed_chart[label])
    matrices=[];swaps=[];keys=[]
    one=field('one',1);zero=field('zero',0)
    for j,op in enumerate(direct):
        if j==3:
            a=field('stutter_a');b=field('stutter_b')
            model.add_allowed_assignments([a[0],b[0]],X.stutter_pairs(q))
            coeffs=[one,b,zero,a,zero,zero];stutter_keys=[a[0],b[0]]
        else:
            coeffs=[field(f'coef{j}_{i}') for i in range(6)];keys.extend(v[0] for v in coeffs)
            invertible(*coeffs[:4])
        a,b,c,d,t,u=coeffs;matrices.append([v[0] for v in coeffs])
        swap=model.new_bool_var(f'swap{j}');swaps.append(swap)
        if j==3:model.add(swap==0)
        for source,dest in op.items():
            dot2(a,xs[source],b,ys[source],t,xs[dest],grid[source])
            dot2(c,xs[source],d,ys[source],u,ys[dest],grid[source])
            model.add(chart[dest]==chart[source]).only_enforce_if([grid[source].Not(),swap.Not()])
            model.add(chart[dest]+chart[source]==2*q*q+1).only_enforce_if([grid[source].Not(),swap])
    model.add_decision_strategy([selector]+stutter_keys+keys+swaps,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
    assert not model.validate(),model.validate()
    return model,chart,matrices,swaps,selector,dict(active=active,gauge=gauge,component_sizes=sorted(map(len,components),reverse=True),exceptional_pairs=candidates,products=len(product_cache))

def complete_chart(active_chart,extras,n):
    chart=[active_chart.get(i) for i in range(n)]
    for tag,label in enumerate(extras):
        if chart[label] is None:chart[label]=n-2+tag
    available=iter(sorted(set(range(n-2))-{v for v in chart if v is not None}))
    for i in range(n):
        if chart[i] is None:chart[i]=next(available)
    assert sorted(chart)==list(range(n));return chart

def fit(direct,q,name,seconds=600,fixed_chart=None):
    start=time.monotonic();model,chart,matrices,swaps,selector,profile=build(direct,q,fixed_chart)
    result=dict(input_sha256=digest(direct),field=q,budget=seconds,workers=16 if q==9 else 1,seed=681,hints=0,
                branching='PARTIAL_FIXED_SEARCH',profile=profile,fixed_chart_sha256=digest(fixed_chart) if fixed_chart is not None else None,
                model_sha256=hashlib.sha256(str(model.proto).encode()).hexdigest(),variables=len(model.proto.variables),constraints=len(model.proto.constraints))
    solver=cp_model.CpSolver();solver.parameters.num_workers=result['workers'];solver.parameters.random_seed=681
    solver.parameters.search_branching=cp_model.PARTIAL_FIXED_SEARCH
    solver.parameters.stop_after_first_solution=True;solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start))
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w',encoding='utf-8') as stream:
        def callback(chunk):stream.write(chunk+'\n');stream.flush()
        solver.log_callback=callback;status=solver.solve(model)
    log=(HERE/(name+'.log')).read_text(encoding='utf-8')
    phase=re.search(r'Starting search at ([0-9.]+)s with ([0-9]+) workers',log)
    presolved=re.search(r'Presolved satisfaction model.*?#Variables:\s*([0-9\x27]+)',log,re.S)
    result.update(status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
                  branches=solver.num_branches,conflicts=solver.num_conflicts,search_start_seconds=float(phase[1]) if phase else None,
                  presolved_variables=int(presolved[1].replace("'",'')) if presolved else None,
                  log_sha256=hashlib.sha256((HERE/(name+'.log')).read_bytes()).hexdigest())
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        extras=profile['exceptional_pairs'][solver.value(selector)]
        points=complete_chart({i:solver.value(v) for i,v in chart.items()},extras,q*q+2)
        transforms=[[solver.value(v) for v in row] for row in matrices];extra_swaps=[solver.value(v) for v in swaps]
        X.validate(direct,q,points,transforms,extra_swaps)
        result.update(chart=points,matrices=transforms,swaps=extra_swaps,extras=extras,witness_sha256=digest([points,transforms,extra_swaps]))
    return result

def preflight():
    out=[]
    for i in range(8):
        source=X.fixture(681100+i,3,negative=i>=4);count=X.oracle3(source['direct'])
        result=fit(source['direct'],3,f'tiny{i}',10)
        assert ('chart' in result)==bool(count) and result['status']!='UNKNOWN'
        out.append(dict(source=source,valid_gauge_charts=count,enumerated_charts=720,result=result))
    return out

def main():
    small=preflight();save('preflight.json',small);print('8 exact F3-chart oracle fixtures PASS',flush=True)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    direct=[]
    for a,u,b,v,length in X.WINDOWS:
        pairs=list(zip(rows[a][u+1:u+length],rows[b][v+1:v+length]));op=dict(pairs)
        assert len(op)==len(set(op.values())) and all(op[x]==y for x,y in pairs);direct.append(op)
    source=X.fixture(681000,9,[len(op) for op in direct[:3]]);save('source.json',source)
    normalized=X.normalize(source);save('normalized_source.json',normalized)
    pinned=fit(source['direct'],9,'source_pinned',10,fixed_chart=normalized);save('pinned.json',pinned)
    print('pinned diagnostic',pinned['status'],pinned['seconds'],flush=True)
    blind=target=None;gate=False
    if 'chart' in pinned:
        blind=fit(source['direct'],9,'source',600);save('source_fit.json',blind)
        gate='chart' in blind;print('blind source',blind['status'],blind['seconds'],flush=True)
        if gate:
            target=fit(direct,9,'target',600);save('target.json',target)
            print('target',target['status'],target['seconds'],flush=True)
    files=[ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',Path(X.__file__),HERE/'preflight.json',HERE/'source.json',HERE/'normalized_source.json',HERE/'pinned.json']+sorted(HERE.glob('*.log'))
    if blind is not None:files.append(HERE/'source_fit.json')
    if target is not None:files.append(HERE/'target.json')
    save('result.json',dict(source_gate=gate,target_admitted=target is not None,hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}))

if __name__=='__main__':main()
