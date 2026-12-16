class Layout:
    def __init__(self,n,T,cap):self.n=n;self.T=T;self.cap=cap;self.variables=self.base=n*n+(T+1)*n+n
    def P(self,x,y):return 1+x*self.n+y
    def M(self,t,x):return 1+self.n*self.n+t*self.n+x
    def Z(self,u):return 1+self.n*self.n+(self.T+1)*self.n+u

def constraints(L,observations=()):
    n,T=L.n,L.T
    for axis in (0,1):
        for x in range(n):
            row=[L.P(x,y) if axis==0 else L.P(y,x) for y in range(n)];yield ['clause',row];yield ['atmost',row,1]
    row=[L.Z(u) for u in range(n)];yield ['clause',row];yield ['atmost',row,1]
    for u in range(n):yield ['clause',[-L.Z(u),L.P(u,u)]];yield ['clause',[-L.Z(u),-L.M(0,u)]]
    for t in range(T):
        for x in range(n):
            for y in range(n):yield ['clause',[-L.P(x,y),-L.M(t+1,x),L.M(t,y)]];yield ['clause',[-L.P(x,y),L.M(t+1,x),-L.M(t,y)]]
    for t in range(T+1):yield ['atmost',[L.M(t,x) for x in range(n)],L.cap]
    for u,t,x in observations:yield ['clause',[-L.Z(u),L.M(t,x)]]
