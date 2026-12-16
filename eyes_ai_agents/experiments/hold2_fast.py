from hold2 import *
from math import gcd
from concurrent.futures import ProcessPoolExecutor
file=Path(__file__)
def norm(pair):
    return min(((x*a%82,y*a%82)for a in range(1,82)if gcd(a,82)==1 for x,y in (pair,pair[::-1])),key=lambda z:((z[1]-z[0])%82,z))
pairs=sorted(set(norm(x) for x in itertools.combinations(range(82),2)))
def project(rows,pair,base=1,hold=None,seconds=3.0):
    a,d=pair[0],(pair[1]-pair[0])%82
    m=cp.CpModel()
    def pos():return m.new_int_var(0,81,'')
    def bit():return m.new_bool_var('')

    cells=set(itertools.chain.from_iterable(ties))
    X={};Y={};B={};toks={}
    clocks={}
    for k in sorted({k for k,t in cells}):
        rr=rows[k]
        tt=([None,None]+tokens(rr[2:],rr[1])) if base else tokens(rr,hold)
        prev=None
        for t in sorted(t for l,t in cells if l==k):
            tok=tt[t];toks[k,t]=tok
            if tok not in X:X[tok]=pos()
            
            B[k,t]=bit()
            phase=m.new_int_var(0,t-base,'')
            clocks[k,t]=phase
            Y[k,t]=X[tok]-d*phase-a*(t-base)
            if prev is None:
                # discard common phase up to first divergence
                gap=t-base
                pass
            else:
                gap=t-prev
                m.add_linear_constraint(phase-old-B[k,prev],0,gap-1)
            prev=t;old=phase
    for (k,i),(l,j) in itertools.combinations(sorted(cells),2):
        if k==l:continue
        n=next((t for t in range(base,min(i,j))if rows[k][t]!=rows[l][t]),min(i,j))
        m.add_linear_constraint(clocks[k,i]-clocks[l,j],n-j,i-n)
    for u,v in itertools.combinations(X.values(),2):m.add(u!=v)
    m.add(next(iter(X.values()))==0)
    for u,v in ties:
        m.add(Y[u]-Y[v]==82*m.new_int_var(-200,200,''));m.add(B[u]==B[v])
    # Tied classes coincide, other repeated inputs remain unconstrained.
    s=cp.CpSolver();s.parameters.infer_all_diffs=False;s.parameters.num_search_workers=3;s.parameters.max_time_in_seconds=seconds
    q=s.solve(m)
    result=[pair,s.status_name(q),s.num_branches,round(s.wall_time,3)]
    if q in (cp.FEASIBLE,cp.OPTIMAL):
        assert len({s.value(v) for v in X.values()})==len(X)
    return result
def trial(pair):return project(D,pair)
def controls():
    out=[]
    for i,steps in enumerate([(2,3),(17,18),(0,41),(2,43),(16,22),(0,1),(29,63),(15,56)]):
        rows,k=plant(22471+i,steps)
        replay(rows,k)
        item=project(rows,norm(steps),seconds=5)
        print(steps,item,flush=True)
        assert item[1] in ('OPTIMAL','FEASIBLE')
        out.append(item)
    return out
if __name__=='__main__':
    print(len(pairs))
    tests=controls()
    with ProcessPoolExecutor(max_workers=6)as ex:out=list(ex.map(trial,pairs))
    print(Counter(x[1]for x in out),[x for x in out if x[1]=='INFEASIBLE'],flush=True)
    file.with_suffix('.json').write_text(json.dumps([tests,out]))
