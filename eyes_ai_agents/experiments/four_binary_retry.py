from four_binary_reason import *
P=Path(__file__)
def test3(case):
    edits,bits,cap,seconds,j=case
    f,ids=layout(data,edits,bits)
    f=f|{('W1',30+j),('E2',35+j)}
    ids=ids|{(k,start+i):999+i for k,start in [('W1',30),('E2',35)] for i in [0,1]}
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
    for k,start,end in [('W1',30,96),('E2',35,106)]:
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
            first,last=(30,96) if k=='W1' else (35,106)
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
    from four_binary_closure import closure
    cases=[(e,b,37,55,j) for e,b in enumerate_cases(data) if e[0] in (6,7) and sum(map(sum,b.values()))==3 and (item:=layout(data,e,b)) and not closure(*item) for j in [0,1]]
    with ProcessPoolExecutor(4) as pool:r=list(pool.map(test3,cases))
    P.with_suffix('.json').write_text(json.dumps(r))
