from four_binary_reason import *
P=Path(__file__)
def test3(case):
    pre,cap,seconds,key=case
    edits=(5,8);j=0;extra=[]
    from four_binary_fork import cases
    bits=next(b for e,b,x in cases() if e==edits and x==j)
    f,ids=layout(data,edits,bits)
    f=f|{('W1',30+j),('E2',35+j)}
    ids=ids|{(k,start+i):999+i for k,start in [('W1',30),('E2',35)] for i in [0,1]}
    ids.update({(k,i):1100+100*n+i for n,(k,end) in enumerate([('W1',30),('E2',35)]) for i in range(25,end)})
    f=set(map(tuple,key['events']))|set(extra)
    ids.update({(k,i):2200+100*n+i for n,(k,start) in enumerate([('W1',96),('E2',106)]) for i in range(start,len(data[k]))})
    m=cp.CpModel()
    def var():return m.new_int_var(0,82,'')
    p=[var() for _ in range(83)];m.add_all_different(p)
    enabled=[m.new_bool_var('') for _ in p]
    m.add(enabled[0]==1)
    for i in range(1,83):m.add(enabled[i]+enabled[i-1]<=1)
    for i in range(83):m.add(p[i]!=0).only_enforce_if(enabled[i])
    m.add(sum(enabled)<=cap)
    heads={i:var() for i in set(ids.values())}
    for k,z in key['roots'].items():
        for t in range(25,len(data[k])):
            h=z.index(data[k][t])
            m.add(heads[ids[k,t]]==h)
            z=z[1:]+z[:1] if h else [z[i] for i in key['perm']]
    def addmod(x,b):
        if not b:return x
        z=var();m.add(x+b==z+83*m.new_bool_var(''));return z
    charts={};root=[var() for _ in range(83)];m.add_all_different(root)
    for k,start,end in [('W1',25,103),('E2',25,118)]:
        events=sorted(t for a,t in f if a==k)
        cards=set(data[k][start:end])
        prev=None;lo=start
        for hi in events+[end-1]:
            rank={c:var() for c in sorted(cards)}
            m.add_all_different(list(rank.values()))
            if prev is None:
                charts[k]=dict(enumerate(root))
                for c in rank:m.add(rank[c]==root[c])
            else:
                for c in rank:m.add_element(rank[c],p,addmod(prev[c],-(lo-1-old)%83))
            for t in range(lo,hi+1):
                h=heads[ids[k,t]]
                m.add(h==0 if (k,t) in f else h!=0)
                m.add_element(h,enabled,1)
                m.add(rank[data[k][t]]==addmod(h,t-lo))
            prev=rank;old=lo;lo=hi+1
    # From entry at 25 rewind shared prefix via fixed trigger dates.
    rank=root
    past={}
    hi=25
    for at in sorted(pre,reverse=True)+[-1]:
        for t in range(hi-1,at,-1):
            for c in ({data['W1'][t],data['E2'][t]} if t==0 else [data['W1'][t]]):
                h=addmod(rank[c],hi-t)
                m.add(h!=0);m.add_element(h,enabled,1)
        if at>=0:
            prev={c:var() for c in {data[k][s] for k in ('W1','E2') for s in range(at+1)}}
            for c in prev:m.add_element(addmod(rank[c],hi-at-1),p,prev[c])
            m.add(prev[data['W1'][at]]==0)
            rank=prev;hi=at
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=4
    solver.parameters.max_time_in_seconds=seconds
    st=solver.solve(m)
    result=dict(events=sorted(f),edits=edits,cap=cap,status=solver.status_name(st),branches=solver.num_branches)
    if st in [cp.FEASIBLE,cp.OPTIMAL]:
        perm=[solver.value(v) for v in p]
        roots={};used=set();paths={}
        for k,r in charts.items():
            first,last=(25,103) if k=='W1' else (25,118)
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
        d=roots['W1']
        for t in range(24,-1,-1):
            d=[d[perm.index(i)] for i in range(83)] if t in pre else d[-1:]+d[:-1]
            for k in ('E2','W1'):
                h=d.index(data[k][t])
                assert (h==0)==(t in pre)
                used.add(h)
        assert len(used)<=cap and all((perm.index(h) if not h else h-1) not in used for h in used)
        result.update(raw0=d,used=sorted(used))
    result['pre']=pre
    print(pre,result['events'],result['status'],result['branches'],len(result.get('used',[])),flush=True)
    return result
if __name__=='__main__':
    from four_binary_fork import cases
    key=next(x for x in json.loads(P.with_name('four_binary_tail_join.json').read_bytes()) if 'perm' in x)
    todo=[(pre,37,30,key) for pre in ([],[24],[12],[20],[14],[7,15,23],[5,11,17,23],[4,9,14,19,24])]
    with ProcessPoolExecutor(4) as pool:r=list(pool.map(test3,todo))
    P.with_suffix('.json').write_text(json.dumps(r))
