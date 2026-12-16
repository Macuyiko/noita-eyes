from clip_project import *
Z=Path(__file__)
def project(rows,edges,fixed):
    model,b,sp=build(rows,edges,fixed)
    for i in fixed:model.add(sp[i]==1)
    c,m,f,g=reduce(rows,edges,fixed)
    bucket={i:j for j,x in enumerate(g) for i in x}
    gaps={}
    for k,i in c:
        x,y=rows[k][i-1:i+1]
        if bucket[x]!=bucket[y] or (x,y) in gaps:continue
        delta=f[y]-f[x]
        fac=min((1,3),key=lambda l:abs((delta*l+41)%83-41).sum())
        w=(fac*delta+41)%83-41
        rhs=sum(int(a)*b[v] for a,v in zip(w,c) if a)
        d=model.new_int_var(1,82,'d')
        z=int(abs(w).sum()//83+5)
        model.add(fac*d==rhs+83*model.new_int_var(-z,z,'wrap'))
        gaps[x,y]=d
    table={}
    for idx,group in enumerate(components(edges)):
        for k,i in group:
            x,y=rows[k][i-1:i+1]
            if (x,y) not in gaps:continue
            d=gaps[x,y];flag=sp[idx]
            model.add(d==1).only_enforce_if([flag,b[k,i]])
            model.add(d==82).only_enforce_if([flag,~b[k,i]])
            if idx not in table:table[idx]=model.new_int_var(2,82,'index')
            model.add(table[idx]==d+b[k,i-1]).only_enforce_if(~flag)
    for i,j in itertools.combinations(table,2):
        u,v=components(edges)[i][0],components(edges)[j][0]
        for x in (0,1):
            model.add(table[i]!=table[j]).only_enforce_if([~sp[i],~sp[j],b[u] if x else ~b[u],~b[v] if x else b[v]])
    return model,b,sp,bucket
def solve(fix,t):
    m,b,sp,bucket=project(data,es,fix)
    if not fix:
        for i in (4,8,25,27):m.add(sp[i]==0)
    # reflection interchanges the bits
    m.add(b[next(iter(b))]==0)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=12;s.parameters.max_time_in_seconds=t
    st=s.solve(m);o=dict(fix=fix,status=s.status_name(st),wall=s.wall_time,branches=s.num_branches)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):o.update(sp=[i for i,x in enumerate(sp) if s.value(x)])
    print(o,flush=True)
    return o
if __name__=='__main__':
    out=[solve(q,12) for q in ([],[4],[8],[25],[27])]
    Z.with_suffix('.json').write_text(json.dumps(out))
