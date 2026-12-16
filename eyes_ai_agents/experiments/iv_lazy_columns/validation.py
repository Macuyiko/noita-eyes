"""Small independent prefix oracle/replay, no solver or producer imports."""
import itertools
def tokens(raw,u,n):
    values=[None if x==u else x for x in range(n)];current=u;out=[]
    for i,c in enumerate(raw):
        if i:assert c!=current and values[c] is not None;out.append(values[c])
        values[current],values[c]=values[c],None;current=c
    return out
def oracle(rows,n,cap):
    for u in range(n):
        labels=[x for x in range(n) if x!=u];streams=[tokens(r,u,n) for r in rows]
        for image in itertools.permutations(labels):
            G=dict(zip(labels,image));needed=set()
            for ss in streams:
                for t,x in enumerate(ss):
                    for _ in range(t):x=G[x]
                    needed.add(x)
            if len(needed)<=cap:return True
    return False
def replay(rows,n,cap,key):
    u=key['u'];G=key['G'];A=key['A'];assert G[u]==u and sorted(G)==list(range(n)) and A==sorted(set(A)) and u not in A and len(A)<=cap;labels=[x for x in range(n) if x!=u];lookup={x:j+1 for j,x in enumerate(labels)};R={j+1:lookup[G[x]] for j,x in enumerate(labels)};S={lookup[x] for x in A};body=0
    for raw in rows:
        pos={x:j for j,x in enumerate([u]+labels)}
        def swap(c):
            top=next(x for x,p in pos.items() if p==0);pos[top],pos[c]=pos[c],0
        swap(raw[0])
        for c in raw[1:]:assert pos[c] in S;swap(c);pos={x:(R[p] if p else 0) for x,p in pos.items()};body+=1
    return body
def boolean_oracle(C):return any(all(any(bits[abs(v)-1]==(v>0) for v in row) for row in C) for bits in itertools.product((False,True),repeat=6))
