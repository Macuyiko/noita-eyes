from clip_project import *
A=Path(__file__)
def basis(rows,edges):
    cells,m,f,buckets=reduce(rows,edges)
    idx={v:i for i,g in enumerate(components(edges)) for v in g}
    offsets=[idx.get(c,c) for c in cells]
    variables=list(dict.fromkeys(offsets))
    transform=np.array([[int(k==v) for v in variables] for k in offsets])
    assert not (m@transform%83).any()
    f=f@transform%83
    return cells,variables,f,buckets
def test(rows,edges,triple,limit=6):
    cells,vs,f,g=basis(rows,edges)
    M=cp_model.CpModel()
    b=[M.new_int_var_from_domain(cp_model.Domain.from_values(triple),'b') for v in vs]
    for G in g:
        for i,j in itertools.combinations(G,2):
            w=min(((k*(f[i]-f[j])+41)%83-41 for k in range(1,42)),key=lambda w:abs(w).sum())
            val=sum(int(c)*x for c,x in zip(w,b) if c)
            for k in range(-int(abs(w).sum()*max(triple)//83),int(abs(w).sum()*max(triple)//83)+1):
                M.add(val!=83*k)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=10;s.parameters.max_time_in_seconds=limit
    st=s.solve(M)
    print(triple,s.status_name(st),s.num_branches,s.wall_time,flush=True)
    if st in [cp_model.FEASIBLE,cp_model.OPTIMAL]:
        x=np.array([s.value(v) for v in b])
        diff=f@x%83
        print([list(map(int,diff[G])) for G in g if len(G)>1])
        return x
if __name__=='__main__':
    for t in [[0,1,2],[0,1,3],[0,1,4],[0,1,5],[0,1,11]]:test(data,es,t)
