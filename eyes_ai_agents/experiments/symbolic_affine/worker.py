from collections import deque
import hashlib,itertools,json,sys,time
from pathlib import Path
import sympy as s
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
branch=sys.argv[1];control='--control' in sys.argv;a,c=s.symbols('a c');variables=(a,c) if branch=='I' else (c,)
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
A=dict(zip(rows['E4'][68:102],rows['W4'][71:105]));B=dict(zip(rows['W1'][29:57],rows['E2'][34:62]));C=dict(zip(rows['E2'][39:71],rows['E2'][74:106]))
if control:C=B
maps=dict(A=A,B=B,C=C);params=dict(A=(a,0),B=(c,1)) if branch=='I' else dict(A=(1,1),B=(c,0))
started=time.monotonic();known={};nonzero_integers=set();reasons=[]
def rational(x):return s.cancel(x)
def polynomial(x):return s.Poly(s.expand(x),*variables,domain=s.ZZ)
def factor(x):
    P=polynomial(x)
    content,ff=s.factor_list(P.as_expr(),*variables)
    return int(content),[(s.Poly(f,*variables,domain=s.ZZ).as_expr(),int(e)) for f,e in ff]
def add_nonzero(x,why):
    x=rational(x);num,den=s.fraction(x)
    for part,role in [(num,'numerator'),(den,'denominator')]:
        assert part!=0
        content,ff=factor(part)
        for p in s.factorint(abs(content)) if abs(content)>1 else []:nonzero_integers.add(int(p))
        for f,e in ff:known[str(f)]=f
        reasons.append(dict(expression=str(part),content=content,factors=[[str(f),e] for f,e in ff],reason=why,part=role))

if branch=='I':
    for x in [a,a-1,c,1-a*c]:add_nonzero(x,'gauge or fixed-point loop')
    q={77:rational(1/(1-a*c))}
else:
    for x in [c,c-1]:add_nonzero(x,'gauge or fixed-point loop')
    q={77:rational(c/(1-c))}
def propagate(q,maps,params):
    graph={}
    for name,m in maps.items():
        mul,add=params[name]
        for x,y in m.items():
            graph.setdefault(x,[]).append((y,mul,add));graph.setdefault(y,[]).append((x,1/s.sympify(mul),-s.sympify(add)/mul))
    queue=deque(q)
    while queue:
        x=queue.popleft()
        for y,mul,add in graph.get(x,[]):
            if y not in q:q[y]=rational(mul*q[x]+add);queue.append(y)
    return q
q=propagate(q,dict(A=A,B=B),params);seed=q.copy();assert len(seed)==23
for x,y in itertools.combinations(sorted(seed),2):add_nonzero(seed[x]-seed[y],f'distinct labels {x},{y}')
anchors=[(x,y) for x,y in C.items() if x in seed and y in seed];assert len(anchors)>=2
x,y=anchors[0];u,v=anchors[1];slope=rational((seed[v]-seed[y])/(seed[u]-seed[x]));intercept=rational(seed[y]-slope*seed[x]);params['C']=(slope,intercept)
add_nonzero(slope,'invertible third affine row')
q=propagate(q,maps,params)
for x,value in q.items():add_nonzero(s.fraction(value)[1],f'coordinate {x} denominator')
constraints=[];distinct={};contradiction=None
def reduce_known(expression):
    content,ff=factor(expression);kept=[];removed=[]
    for f,e in ff:(removed if str(f) in known else kept).append((f,e))
    integer=content
    for p in nonzero_integers:
        while integer and integer%p==0:integer//=p
    result=s.expand(integer*s.prod(f**e for f,e in kept))
    return result,dict(original=str(expression),content=content,factors=[[str(f),e] for f,e in ff],removed=[[str(f),e] for f,e in removed],reduced_integer=integer,reduced=str(result))
for name,m in maps.items():
    mul,add=params[name]
    for x,y in m.items():
        if x not in q:continue
        residual=rational(q[y]-mul*q[x]-add);num,den=s.fraction(residual)
        if num==0:continue
        add_nonzero(den,f'residual {name}:{x},{y} denominator')
        reduced,record=reduce_known(num);record.update(edge=[name,x,y],denominator=str(den));constraints.append(record)
        distinct[str(reduced)]=reduced
        if not reduced.free_symbols and abs(int(reduced))==1:contradiction=dict(kind='NONZERO_RESIDUAL',constraint=record);break
    if contradiction:break
print(branch,'control',control,'coordinates',len(q),'residuals',len(constraints),'distinct',len(distinct),'contradiction',bool(contradiction),flush=True)
resultants=[]
if not contradiction:
    polys=list(distinct.values())
    for first,second in itertools.combinations(polys,2):
        value=s.resultant(first,second,c)
        if value==0:continue
        reduced,record=reduce_known(value);record.update(left=str(first),right=str(second),eliminated='c');resultants.append(record)
        if not reduced.free_symbols and abs(int(reduced))==1:contradiction=dict(kind='NONZERO_RESULTANT',resultant=record);break
if control:assert not constraints and not contradiction
out=dict(branch=branch,control=control,sympy_version=s.__version__,status='SYMBOLIC_CERTIFICATE_REQUIRES_AUDIT' if contradiction else 'UNRESOLVED',
    seed_coordinates={str(x):str(v) for x,v in seed.items()},coordinates={str(x):str(v) for x,v in q.items()},affine_rows={k:list(map(str,v)) for k,v in params.items()},
    anchors=anchors,nonzero_reasons=reasons,known_nonzero_factors=sorted(known),known_nonzero_primes=sorted(nonzero_integers),constraints=constraints,
    resultants=resultants,certificate=contradiction,seconds=time.monotonic()-started,
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['data/corpus.json','experiments/symbolic_affine/PLAN.md','experiments/symbolic_affine/worker.py']})
name=branch+('_control' if control else '')
(HERE/(name+'.json')).write_text(json.dumps(out,indent=2)+'\n');print(name,out['status'],round(out['seconds'],3),flush=True)
