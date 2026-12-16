"""Eager whole-column enables plus necessary non-dummy row/column degree."""
from edges import links
def edge_id(x,y,n,T):return n*T+n+1+x*n+y
def frames(n,T):
    Z=lambda x:n*T+1+x
    for x in range(n):
        for y in range(n):
            e=edge_id(x,y,n,T)
            yield from links(e,x,y,n,T)
            yield [-e,-Z(x)]
            yield [-e,-Z(y)]
    for x in range(n):yield [Z(x)]+[edge_id(x,y,n,T) for y in range(n)]
    for y in range(n):yield [Z(y)]+[edge_id(x,y,n,T) for x in range(n)]
