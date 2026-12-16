def base(full,n=83):
    assert full and all(0<=v<n for v in full);h=full[0];head=h;R=list(range(n));out=[]
    for c in full[1:]:
        if c==head:raise ValueError('FORBIDDEN_BODY_PIVOT')
        x=R[c];assert x!=h;out.append(x);R[head]=x;R[c]=h;head=c
    return out
def decode(full,u,n=83):
    assert 0<=u<n;h=full[0];return [h if b==u else b for b in base(full,n)]
def encode(u,h,codes,n=83):
    assert 0<=u<n and 0<=h<n;D=list(range(n));D[u],D[h]=D[h],D[u];full=[h]
    for x in codes:
        if not 0<=x<n or x==u:raise ValueError('FORBIDDEN_BODY_SELECTOR')
        full.append(D[x]);D[u],D[x]=D[x],D[u]
    return full
