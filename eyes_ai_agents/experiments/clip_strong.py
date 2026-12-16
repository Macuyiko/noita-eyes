from clip_two import *
D=Path(__file__)
def strong(rows,edges,fixed):
    model,b,sp,bucket=project(rows,edges,fixed)
    c,m,f,g=reduce(rows,edges,fixed)
    def modform(r,zero):
        w=min(((r*k+41)%83-41 for k in range(1,42)),key=lambda a:abs(a).sum())
        size=int(abs(w).sum())
        if size<83 and not zero:
            model.add(sum(int(a)*b[v] for a,v in zip(w,c) if a)!=0)
            return
        expr=sum(int(a)*b[v] for a,v in zip(w,c) if a)
        if zero:model.add(expr==83*model.new_int_var(-size//83,size//83,'wrap'))
        else:
            for j in range(-int(size/166),int(size/166)+1):
                model.add(expr!=83*j)
    for r in m:
        if any(r):modform(r,True)
    for a in g:
        for i,j in itertools.combinations(a,2):modform(f[i]-f[j],False)
    return model,b,sp,bucket
def run(fix,t):
    m,b,sp,bucket=strong(data,es,fix)
    m.add(b[next(iter(b))]==0)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=12;s.parameters.max_time_in_seconds=t
    st=s.solve(m);o=dict(fix=fix,status=s.status_name(st),wall=s.wall_time,branches=s.num_branches)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):o.update(sp=[i for i,x in enumerate(sp) if s.value(x)],bits=[s.value(x) for x in b.values()])
    print({k:v for k,v in o.items() if k!='bits'},flush=True)
    return o
if __name__=='__main__':
    out=[run(q,20) for q in ([8],[4])]
    D.with_suffix('.json').write_text(json.dumps(out))
