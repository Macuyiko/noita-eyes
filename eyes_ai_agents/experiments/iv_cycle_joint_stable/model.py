import hashlib,json
pack=lambda x:json.dumps(x,separators=(',',':')).encode()

def frames(m,lengths,cap,events):
    assert sum(lengths)==m and lengths==sorted(lengths) and sorted(set(map(tuple,events)))==list(map(tuple,events))
    R=[];start=0
    for n in lengths:R.extend(start+(j+1)%n for j in range(n));start+=n
    for x in range(m):
        row=[1+x*m+p for p in range(m)];yield ['clause',row];yield ['card',row,1]
    for p in range(m):
        col=[1+x*m+p for x in range(m)];yield ['clause',col];yield ['card',col,1]
    yield ['card',[1+m*m+p for p in range(m)],cap]
    for x in range(m):
        times=[t for t,y in events if y==x]
        for p in range(m):
            required=set()
            for t in times:
                q=p
                for _ in range(t):q=R[q]
                required.add(q)
            for q in sorted(required):yield ['clause',[-(1+x*m+p),1+m*m+q]]

def metadata(job):
    h=hashlib.sha256();clauses=cards=0
    for f in frames(job['m'],job['lengths'],job['cap'],job['events']):
        h.update(pack(f)+b'\n');clauses+=f[0]=='clause';cards+=f[0]=='card'
    return dict(variables=job['m']**2+job['m'],clauses=clauses,cards=cards,formula_sha256=h.hexdigest())
