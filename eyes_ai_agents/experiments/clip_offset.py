from clip_bits import *
V=Path(__file__)
def physical(rows,edges):
    m,b,sp=build(rows,edges)
    T=m.new_int_var(1,41,'T')
    r={x:m.new_int_var(0,82,'rank') for x in {rows[k][i] for k,i in b}}
    m.add(r[26]==0)
    for x,y in itertools.combinations(r,2):m.add(r[x]!=r[y])
    # a = head - u, -u<=a<=81-u ; u=82-T
    for g,flag in zip(components(edges),sp):
        a=m.new_int_var(-81,40,'offset')
        m.add(a>=T-82);m.add(a<=T-1)
        m.add(a==0).only_enforce_if(flag)
        m.add(a>=1).only_enforce_if([~flag,b[g[0]]])
        m.add(a<=-1).only_enforce_if([~flag,~b[g[0]]])
        for k,i in g:
            x,y=rows[k][i-1:i+1]
            m.add(r[y]-r[x]==a+b[k,i]-b[k,i-1]+83*m.new_int_var(-1,1,'wrap'))
            if flag is not None:
                m.add_linear_expression_in_domain(r[y]-r[x],cp_model.Domain.from_values([-82,-1,1,82])).only_enforce_if(flag)
    for k,i in b:
        x=rows[k][i]
        if (k,i-1) in b:continue
        y=rows[k][i-1]
        if y not in r:continue
        d=m.new_int_var(1,82,'gap')
        m.add(d==r[x]-r[y]+83*m.new_bool_var('wrap'))
        m.add(d<=T).only_enforce_if(b[k,i]);m.add(d>=T).only_enforce_if(~b[k,i])
    return m,b,r,T,sp
if __name__=='__main__':
    m,b,r,T,sp=physical(data,es)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=12;solver.parameters.max_time_in_seconds=75
    solver.parameters.log_to_stdout=False;solver.parameters.log_search_progress=True
    with V.with_suffix('.log').open('w') as f:
        solver.log_callback=lambda s:f.write(s+'\n')
        st=solver.solve(m)
    result=dict(status=solver.status_name(st),branches=solver.num_branches,wall=solver.wall_time)
    print(result)
    if st in [cp_model.FEASIBLE,cp_model.OPTIMAL]:
        result.update(ranks={x:solver.value(v) for x,v in r.items()},T=solver.value(T),sp=[solver.value(v) for v in sp],bits={str(x):solver.value(v) for x,v in b.items()})
    V.with_suffix('.json').write_text(json.dumps(result))
