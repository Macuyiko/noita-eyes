from four_binary_tail import *
P=Path(__file__)
def test3(case):
    edits,bits,j,both,f,ids,extra,cap,seconds=case
    f=f|set(extra)
    suffix=[(k,t) for k,l in [('W1',96),('E2',106)] for t in range(l,len(data[k]))]
    ids=ids|{x:2222+i for i,x in enumerate(suffix)}
    m=cp.CpModel()
    def var():return m.new_int_var(0,82,'')
    p=[var() for _ in range(83)];m.add_all_different(p)
    enabled=[m.new_bool_var('') for _ in p]
    m.add(enabled[0]==1)
    for i in range(1,83):m.add(enabled[i]+enabled[i-1]<=1)
    for i in range(83):m.add(p[i]!=0).only_enforce_if(enabled[i])
    m.add(sum(enabled)<=cap)
    heads={i:var() for i in set(ids.values())}
    def addmod(x,b):
        if not b:return x
        z=var();m.add(x+b==z+83*m.new_bool_var(''));return z
    charts={}
    for k,start,end in [('W1',30,103),('E2',35,118)]:
        events=sorted(t for a,t in f if a==k)
        cards=set(data[k][start:end])
        prev=None;lo=start
        for hi in events+[end-1]:
            rank={c:var() for c in sorted(cards)}
            m.add_all_different(list(rank.values()))
            if prev is None:charts[k]=rank
            else:
                for c in rank:m.add_element(rank[c],p,addmod(prev[c],-(lo-1-old)%83))
            for t in range(lo,hi+1):
                h=heads[ids[k,t]]
                m.add(h==0 if (k,t) in f else h!=0)
                m.add_element(h,enabled,1)
                m.add(rank[data[k][t]]==addmod(h,t-lo))
            prev=rank;old=lo;lo=hi+1
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=4
    solver.parameters.max_time_in_seconds=seconds
    st=solver.solve(m)
    result=dict(events=sorted(f),edits=edits,cap=cap,status=solver.status_name(st),branches=solver.num_branches)
    if st in [cp.FEASIBLE,cp.OPTIMAL]:
        perm=[solver.value(v) for v in p]
        roots={};used=set();paths={}
        for k,r in charts.items():
            first,last=(30,103) if k=='W1' else (35,118)
            fixed={solver.value(pos):c for c,pos in r.items()}
            free=iter(sorted(set(range(83))-set(r)))
            z=[fixed[i] if i in fixed else next(free) for i in range(83)]
            roots[k]=z
            for t in range(first,last):
                h=z.index(data[k][t]);used.add(h)
                assert paths.setdefault(ids[k,t],h)==h
                assert (h==0)==((k,t) in f)
                z=z[1:]+z[:1] if h else [z[i] for i in perm]
        assert len(used)<=cap and all((perm.index(h) if not h else h-1) not in used for h in used)
        result.update(used=sorted(used),roots=roots,perm=perm)
    print(result['events'],result['status'],result['branches'],len(result.get('used',[])),flush=True)
    return result
if __name__=='__main__':
    todo=[(*c,(('W1',t),),37,30) for c in branches() if c[0][0] in (5,6) and not c[3] for t in (96,97,98)]
    with ProcessPoolExecutor(4) as pool:r=list(pool.map(test3,todo))
    P.with_suffix('.json').write_text(json.dumps(r))
