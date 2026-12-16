"""Enable implies whole shifted-column equality; reverse is intentionally absent."""
def links(e,x,y,n,T):
    for t in range(T-1):
        a=1+(t+1)*n+x;b=1+t*n+y
        yield [-e,-a,b]
        yield [-e,a,-b]
