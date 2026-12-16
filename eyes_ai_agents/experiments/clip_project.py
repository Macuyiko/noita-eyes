from fresh_inputs import *
import numpy as np
data=json.loads(C.read_bytes())['full']
es=policies(data)[1]
def reduce(rows,edges,fixed=()):
 c=sorted({(k,i-d) for e in edges for k,i in e[:2] for d in (0,1)})
 edges=list(edges)+[(components(edges)[j][0],) for j in fixed]
 M=np.zeros((len(edges),83+len(c)),dtype=int)
 for z,e in enumerate(edges):
    for (a,i),sign in zip(e[:2],(1,-1)):
        for y,w in [(i,sign),(i-1,-sign)]:
            M[z,rows[a][y]]+=w
            M[z,83+c.index((a,y))]-=w
 m=M%83;k=0;free=np.eye(m.shape[1],dtype=int)
 for i in range(83):
    if not any(m[k:,i]):continue
    t=k+np.argmax(m[k:,i]);m[[k,t]]=m[[t,k]];m[k]=m[k]*pow(int(m[k,i]),-1,83)%83
    n=m[:,i].copy();n[k]=0;m=(m-n[:,None]*m[k])%83
    free=(free-free[:,i,None]*m[k])%83;k+=1
 groups=defaultdict(list)
 for i,row in enumerate(free[:83]):groups[tuple(row[:83])].append(i)
 return c,m[k:,83:],free[:83,83:],list(groups.values())

from ortools.sat.python import cp_model
def build(rows,edges,fixed):
 c,m,f,g=reduce(rows,edges,fixed)
 model=cp_model.CpModel()
 b={v:model.new_bool_var('state') for v in c}
 def form(r):
    return sum(int(a)*b[v] for a,v in zip((r+41)%83-41,c) if a)
 for r in m:
    if any(r):
        if abs((r+41)%83-41).sum()>=83:continue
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


def add_projection(fixed,data=data,es=es):
    model,b,sp=build(data,es,fixed)
    for i in fixed:model.add(sp[i]==1)
    c,m,f,g=reduce(data,es,fixed)
    T=model.new_int_var(1,41,'T')
    bucket={i:j for j,x in enumerate(g) for i in x}
    gaps={}
    for k,i in c:
        x,y=data[k][i-1:i+1]
        if bucket[x]!=bucket[y]:continue
        if (x,y) not in gaps:
            delta=f[y]-f[x]
            fac=min((1,3),key=lambda l:abs((delta*l+41)%83-41).sum())
            w=(fac*delta+41)%83-41
            rhs=sum(int(a)*b[v] for a,v in zip(w,c) if a)
            d=model.new_int_var(1,82,'d')
            z=int(abs(w).sum()//83+5)
            model.add(fac*d==rhs+83*model.new_int_var(-z,z,'wrap'))
            gaps[x,y]=d
        d=gaps[x,y]
        model.add(d<=T).only_enforce_if(b[k,i]);model.add(d>=T).only_enforce_if(~b[k,i])
        if (k,i-1) in b:
            model.add(d<T).only_enforce_if([b[k,i],b[k,i-1]])
            model.add(d>T).only_enforce_if([~b[k,i],~b[k,i-1]])
    for idx,group in enumerate(components(es)):
        for k,i in group:
            x,y=data[k][i-1:i+1]
            if (x,y) not in gaps:continue
            model.add(gaps[x,y]==1).only_enforce_if([sp[idx],b[k,i]])
            model.add(gaps[x,y]==82).only_enforce_if([sp[idx],~b[k,i]])
    return model,b,sp,T
def solve(fix,t):
    if fix:m,b,sp,T=add_projection(fix)
    else:
        m,b,sp=build(data,es,[])
        for j in (4,8,25,27):m.add(sp[j]==0)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=12;s.parameters.max_time_in_seconds=t
    st=s.solve(m);o=dict(fix=fix,status=s.status_name(st),wall=s.wall_time,branches=s.num_branches)
    if fix and st in (cp_model.OPTIMAL,cp_model.FEASIBLE):o.update(sp=[i for i,x in enumerate(sp) if s.value(x)],T=s.value(T))
    print(o,flush=True)
    return o
if __name__=='__main__':
    out=[solve([],15)]+[solve([j],25) for j in (4,8,25,27)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

