"""Small lazy-Hall schema; no solver or source truth."""
from collections import defaultdict

def token_rows(rows,u,n):
    out=[]
    for raw in rows:
        owner={x:x for x in range(n) if x!=u};top=u;body=[]
        for j,c in enumerate(raw):
            if j==0:
                if c!=u:owner[u]=owner.pop(c)
            else:
                assert c!=top;x=owner.pop(c);body.append(x);owner[top]=x
            top=c
        out.append(body)
    return out

def base(n,T,cap,rows):
    M=lambda t,x:1+t*n+x;Z=lambda u:1+T*n+u
    yield ['clause',[Z(u) for u in range(n)]]
    yield ['atmost',[Z(u) for u in range(n)],1]
    for u in range(n):
        for t in range(T):yield ['clause',[-Z(u),-M(t,u)]]
    for t in range(T):
        yield ['atmost',[M(t,x) for x in range(n)],cap]
        yield ['atmost',[-M(t,x) for x in range(n)],n-cap]
    for u in range(n):
        for ss in token_rows(rows,u,n):
            for t,x in enumerate(ss):yield ['clause',[-Z(u),M(t,x)]]

def matching(rows,u,n):
    T=len(rows);cols=[sum((row>>x&1)<<t for t,row in enumerate(rows)) for x in range(n)];mask=(1<<(T-1))-1;L=defaultdict(list);R=defaultdict(list)
    for x in range(n):
        if x!=u:L[cols[x]>>1].append(x);R[cols[x]&mask].append(x)
    for sig in sorted(L):
        if len(L[sig])>len(R[sig]):return dict(status='HALL',signature=sig,S=L[sig],N=R[sig])
    G=list(range(n))
    for sig,xs in L.items():
        for x,y in zip(xs,R[sig]):G[x]=y
    return dict(status='MATCHED',G=G)

def witnesses(rows,u,n,S,N):
    out=[];T=len(rows)
    for x in S:
        for y in range(n):
            if y==u or y in N:continue
            t=next(t for t in range(T-1) if (rows[t+1]>>x&1)!=(rows[t]>>y&1));a=1+(t+1)*n+x;b=1+t*n+y;out.append([x,y,t,min(a,b),max(a,b)])
    return out

def equality(e,a,b):
    return [[-e,-a,b],[-e,a,-b],[e,a,b],[e,-a,-b]]
