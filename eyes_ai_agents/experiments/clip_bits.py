from clip_potential import *
from clip_linear import cp_model
Z=Path(__file__)
def build(rows,edges):
 c,m,f,g=reduce(rows,edges)
 model=cp_model.CpModel()
 b={v:model.new_bool_var('state') for v in c}
 def form(r):
    return sum(int(a)*b[v] for a,v in zip((r+41)%83-41,c) if a)
 for r in m:
    if any(r):
        assert abs((r+41)%83-41).sum()<83
        model.add(form(r)==0)
 for bucket in g:
    for x,y in itertools.combinations(bucket,2):
        v=f[x]-f[y]
        u=min([(v*k+41)%83-41 for k in (1,3)],key=lambda r:abs(r).sum())
        if abs(u).sum()<83:model.add(form(u)!=0)
 special=[]
 for group in components(edges):
    flag=model.new_bool_var('exception');special.append(flag)
    for k,i in group:
        model.add(b[k,i]+b[k,i-1]==1).only_enforce_if(flag)
        model.add(b[k,i]==b[group[0]]).only_enforce_if(~flag)
    for (a,i),(k,j) in itertools.combinations(group,2):
        if rows[a][i]==rows[k][j] and rows[a][i-1]==rows[k][j-1]:
            model.add(b[a,i-1]==b[k,j-1])
        if (rows[a][i]==rows[k][j])!=(rows[a][i-1]==rows[k][j-1]):
            model.add(b[a,i-1]!=b[k,j-1])
 for i,group in enumerate(components(edges)):
    for j,other in enumerate(components(edges)):
        if any((k,t+1) in other and rows[k][t-1]!=rows[k][t+1] for k,t in group):
            model.add_bool_or([~special[i],~special[j]])
 return model,b,special
def run():
 model,b,sp=build(data,es)
 model.add(b[next(iter(b))]==0)
 model.minimize(sum(sp))
 solver=cp_model.CpSolver()
 solver.parameters.num_search_workers=12;solver.parameters.max_time_in_seconds=15
 st=solver.solve(model)
 print(solver.status_name(st),solver.num_branches,solver.wall_time)
 if st in [cp_model.FEASIBLE,cp_model.OPTIMAL]:print([i for i,v in enumerate(sp) if solver.value(v)])
if __name__=='__main__':run()
