from collections import deque
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,corpus.values()))==1036
A=dict(zip(corpus['E4'][68:102],corpus['W4'][71:105]));B=dict(zip(corpus['W1'][29:57],corpus['E2'][34:62]));bi={y:x for x,y in B.items()}
assert A[bi[63]]==60 and bi[A[63]]==49 and B[A[77]]==77
for m,chain in [(A,[33,77,79,63,31,69,17]),(B,[20,19,49,31])]:assert len(set(chain))==len(chain) and all(m[x]==y for x,y in zip(chain,chain[1:]))
adj={x:set() for x in range(83)}
for m in [A,B]:
    for x,y in m.items():adj[x].add(y);adj[y].add(x)
component={77};queue=[77]
while queue:
    x=queue.pop()
    for y in adj[x]-component:component.add(y);queue.append(y)
assert len(component)==23
def prime(p):return p>=2 and all(p%d for d in range(2,math.isqrt(p)+1))
cases=[]
for M in range(83,89):
    possibilities=[]
    for p in range(2,M+1):
        if not prime(p):continue
        v=p
        while v<=M:
            if M%v==0 and v>=23:
                for h in range(2,v):
                    if (v-1)%h==0 and (M//v-1)%h==0:
                        possibilities.append(dict(characteristic=p,translation_size=v,multiplier_size=h,rejected_involutions=h==2))
            v*=p
    allowed=[x for x in possibilities if not x['rejected_involutions']]
    assert ([(x['translation_size'],x['multiplier_size']) for x in allowed]==[(83,41),(83,82)] if M==83 else not allowed)
    cases.append(dict(carrier=M,possibilities=possibilities,pair_allowed=allowed))

def field(p,quadratic=False):
    q=p*p if quadratic else p
    def add(x,y):return (x%p+y%p)%p+p*((x//p+y//p)%p) if quadratic else (x+y)%p
    def neg(x):return next(y for y in range(q) if add(x,y)==0)
    def mul(x,y):
        if not quadratic:return x*y%p
        a,b=x%p,x//p;c,d=y%p,y//p
        return (a*c-b*d)%p+p*((a*d+b*c)%p)
    inverses={x:next(y for y in range(1,q) if mul(x,y)==1) for x in range(1,q)}
    assert all(mul(x,inverses[x])==1 for x in inverses)
    return q,add,neg,mul
def test_field(p,quadratic=False):
    q,add,neg,mul=field(p,quadratic);identity=tuple(range(q))
    actions=[tuple(add(mul(a,x),b) for x in range(q)) for a in range(1,q) for b in range(q)]
    translations={tuple(add(x,b) for x in range(q)):b for b in range(q)}
    checked=0
    for f in actions:
        for g in actions:
            if tuple(f[g[x]] for x in range(q))==tuple(g[f[x]] for x in range(q)):continue
            product=tuple(g[f[x]] for x in range(q));fixed=[x for x in range(q) if product[x]==x]
            if not fixed:continue
            assert len(fixed)==1;u=fixed[0];G={identity};todo=deque([identity])
            while todo:
                h=todo.popleft()
                for gen in [f,g]:
                    new=tuple(gen[h[x]] for x in range(q))
                    if new not in G:G.add(new);todo.append(new)
            V={translations[h] for h in G if h in translations};H={add(h[1],neg(h[0])) for h in G};v=len(V);hh=len(H)
            assert v>1 and hh>=2 and len(G)==v*hh and (v-1)%hh==0
            tmp=v
            while tmp%p==0:tmp//=p
            assert tmp==1
            principal={h[u] for h in G};assert principal=={add(u,x) for x in V} and len(principal)==v
            left=set(range(q))-principal;orbits=[]
            while left:
                x=min(left);orbit={h[x] for h in G};assert len(orbit)==len(G);left-=orbit;orbits.append(orbit)
            for bits in range(1<<len(orbits)):
                M=v+sum(len(orbit) for i,orbit in enumerate(orbits) if bits>>i&1)
                assert M%v==0 and (M//v-1)%hh==0
            checked+=1
    return dict(p=p,size=q,noncommuting_fixed_product_pairs_checked=checked)
examples=[test_field(3),test_field(5),test_field(7),test_field(3,True)]
pair=json.loads((ROOT/'experiments/strong_pair_affine/pair_chart.json').read_bytes());q=pair['q'];assert sorted(q)==list(range(83))
assert all((q[y]-2*q[x])%83==0 for x,y in A.items()) and all((q[y]-4*q[x]-1)%83==0 for x,y in B.items())
F=lambda x:2*x%83;G=lambda x:(4*x+1)%83;fi=lambda x:pow(2,-1,83)*x%83;gi=lambda x:pow(4,-1,83)*(x-1)%83
assert all(F(G(fi(gi(x))))==(x+1)%83 for x in range(83))
extended_A=[F(x) for x in range(83)]+[83];extended_B=[G(x) for x in range(83)]+[83]
assert sorted(extended_A)==sorted(extended_B)==list(range(84))
assert extended_A[83]==extended_B[83]==83
assert any(extended_A[extended_B[x]]!=extended_B[extended_A[x]] for x in range(84))
old=json.loads((ROOT/'experiments/strong_pair_affine/audit.json').read_bytes());assert old['status']=='PASS' and old['result_sha256']==sha(ROOT/'experiments/strong_pair_affine/result.json')
assert old['summary']['actual']['third']==dict(ANCHOR_CONTRADICTION=1325,JOINT_GRAPH_CONTRADICTION=8)
files=[ROOT/'data/corpus.json',ROOT/'experiments/strong_pair_affine/audit.json',ROOT/'experiments/strong_pair_affine/pair_chart.json']+[HERE/p for p in ['THEOREM.md','CLOSED_CARRIER_PLAN.md','carrier_check.py']]
out=dict(status='PASS',component_size=23,carrier_cases=cases,finite_field_examples=examples,
         formal_fixed_infinity_84_counterexample_checked=True,
         closed_83_any_scalar_field_reduces_to_F83=True,pair_excludes_closed_84_to_88=True,unrestricted_unseen_points_decided=False,
         hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in files})
(HERE/'carrier_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
