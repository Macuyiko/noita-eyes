from four_binary_domains import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def trial(case):
    length,second,special=case
    d,ed=initial(data,heads)
    if length>=4:
        d[0,82,:]=False;d[0,82,1]=True
    if special is not None:
        d[0,49,:]=False;d[0,49,special]=True
    assert propagate_m(d,ed)
    m=cp.CpModel()
    def var():return m.new_int_var(0,82,'')
    def mod(x,dt):
        if not dt:return x
        y=var()
        m.add(y==x-dt+83*m.new_bool_var(''))
        return y
    def chan(s,c):return m.new_int_var_from_domain(cp.Domain.from_values(np.flatnonzero(d[s,c]).tolist()),'')
    p=[chan(-1,i) for i in range(83)]
    root=[chan(0,c) for c in range(83)]
    m.add_all_different(p);m.add_all_different(root)
    enabled=[m.new_bool_var('') for _ in range(83)]
    for i in H:m.add(enabled[i]==1)
    for i in range(1,83):m.add(enabled[i]+enabled[i-1]<=1)
    m.add(sum(enabled)<=37);m.add(enabled[4]==0)
    charts={0:root}
    last={}
    for k in ['W1','E2']:
        for t in range(25,len(data[k])):last[k,data[k][t]]=t
    evt=[(k,t) for k in ('W1','E2') for t in range(25,len(data[k])) if not heads[k,t]]
    for (s,r,dt),(k,t) in zip(ed,evt):
        chart={c:chan(r,c) for c in range(83) if last.get((k,c),0)>t}
        m.add_all_different(list(chart.values()))
        for c,h in chart.items():m.add_element(h,p,mod(charts[s][c],dt))
        charts[r]=chart
    if length:
        for i in range(25,25+length):
            if i>=27:break
            h=mod(root[data['E1'][i]],i-25)
            m.add_element(h,enabled,1)
        for i in range(27,25+length):
            # One flip at raw26, possible further flip at 27.
            h=var();m.add_element(h,enabled,1)
            if second and i>27:
                u=var()
                m.add_element(mod(h,(28-i)%83),p,u)
            else:u=mod(h,(27-i)%83)
            if i==27:m.add(h==0 if second else h!=0)
            elif i<24+length:m.add(h!=0)
            m.add_element(u,p,mod(root[data['E1'][i]],1))
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=4
    solver.parameters.max_time_in_seconds=35
    st=solver.solve(m)
    out=dict(case=case,status=solver.status_name(st),branches=solver.num_branches)
    if st in [cp.FEASIBLE,cp.OPTIMAL]:
        deck=sorted(range(83),key=lambda c:solver.value(root[c]))
        perm=[solver.value(u) for u in p]
        extra=[]
        for k,lastpos in [('W1',103),('E2',118),('E1',25+length)]:
            z=deck[:]
            for t in range(25,lastpos):
                h=z.index(data[k][t])
                if k=='E1':extra.append(h)
                else:assert h==heads[k,t]
                z=z[1:]+z[:1] if h else [z[i] for i in perm]
        used=H|set(extra)
        assert all((perm.index(h) if not h else h-1) not in used for h in used) and len(used)<=37
        out.update(deck=deck,perm=perm,extra=extra)
    print(case,out['status'],out.get('extra'),out['branches'],flush=True)
    return out
if __name__=='__main__':
    todo=[(4,False,None),(4,True,None),(0,False,4),(0,False,53)]
    with ProcessPoolExecutor(4) as pool:r=list(pool.map(trial,todo))
    P.with_suffix('.json').write_text(json.dumps(r))
