"""Canonical initial-card-slot representation of the stated pivot-swap model."""
def decode(full,n=83):
    assert full and all(0<=v<n for v in full);h=full[0];head=h;R=list(range(n));codes=[]
    for c in full[1:]:
        if c==head:raise ValueError('FORBIDDEN_PIVOT_OUTPUT')
        x=R[c];assert x!=h;codes.append(x);R[head]=x;R[c]=h;head=c
    return codes
def encode(h,codes,n=83):
    assert 0<=h<n;deck=list(range(n));full=[h]
    for x in codes:
        if not 0<=x<n or x==h:raise ValueError('FORBIDDEN_PIVOT_SELECTOR')
        full.append(deck[x]);deck[x],deck[h]=deck[h],deck[x]
    return full
