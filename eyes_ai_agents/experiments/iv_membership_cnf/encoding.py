import itertools

class Layout:
    def __init__(self,n,T,cap):
        self.n=n;self.T=T;self.cap=cap;self.base=n*n+(T+1)*n+n;self.offset=[0]
        for i in range(1,n+1):self.offset.append(self.offset[-1]+min(cap+1,i))
        self.variables=self.base+(T+1)*self.offset[-1]
    def P(self,x,y):return 1+x*self.n+y
    def M(self,t,x):return 1+self.n*self.n+t*self.n+x
    def Z(self,u):return 1+self.n*self.n+(self.T+1)*self.n+u
    def D(self,t,i,k):
        if k==0:return True
        if k>i:return False
        return self.base+t*self.offset[-1]+self.offset[i-1]+k

def negate(v):return not v if type(v) is bool else -v
def simplify(values):
    out=[]
    for v in values:
        if type(v) is bool:
            if v:return None
        elif -v in out:return None
        elif v not in out:out.append(v)
    return out

def clauses(L,observations=()):
    n,T,cap=L.n,L.T,L.cap
    for axis in (0,1):
        for x in range(n):
            row=[L.P(x,y) if axis==0 else L.P(y,x) for y in range(n)];yield row
            for a,b in itertools.combinations(row,2):yield [-a,-b]
    row=[L.Z(u) for u in range(n)];yield row
    for a,b in itertools.combinations(row,2):yield [-a,-b]
    for u in range(n):yield [-L.Z(u),L.P(u,u)];yield [-L.Z(u),-L.M(0,u)]
    for t in range(T):
        for x in range(n):
            for y in range(n):yield [-L.P(x,y),-L.M(t+1,x),L.M(t,y)];yield [-L.P(x,y),L.M(t+1,x),-L.M(t,y)]
    for t in range(T+1):
        for i in range(1,n+1):
            for k in range(1,min(cap+1,i)+1):
                z=L.D(t,i,k);a=L.D(t,i-1,k);b=L.M(t,i-1);c=L.D(t,i-1,k-1)
                for row in ((negate(a),z),(-b,negate(c),z),(-z,a,b),(-z,a,c)):
                    out=simplify(row)
                    if out is not None:yield out
        if cap<n:yield [-L.D(t,n,cap+1)]
    for t in range(1,T+1):
        for k in range(1,min(cap,n)+1):yield [-L.D(0,n,k),L.D(t,n,k)];yield [L.D(0,n,k),-L.D(t,n,k)]
    for u,t,x in observations:yield [-L.Z(u),L.M(t,x)]

def extend(L,primary):
    value=primary[:]+[False]*(L.variables-L.base)
    for t in range(L.T+1):
        count=0
        for i in range(1,L.n+1):
            count+=bool(value[L.M(t,i-1)])
            for k in range(1,min(L.cap+1,i)+1):value[L.D(t,i,k)]=count>=k
    return value

def witness(L,u,G,A):
    v=[False]*(L.base+1)
    for x,y in enumerate(G):v[L.P(x,y)]=True
    v[L.Z(u)]=True;state=list(range(L.n))
    for t in range(L.T+1):
        for x in range(L.n):v[L.M(t,x)]=state[x] in A
        state=[G[state[x]] for x in range(L.n)]
    return extend(L,v)
