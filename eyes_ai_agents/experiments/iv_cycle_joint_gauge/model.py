import hashlib,json
from base import frames as base_frames
pack=lambda x:json.dumps(x,separators=(',',':')).encode()

def prefix_id(m,c,x):return 1+m*m+m+c*(m+1)+x

def frames(m,lengths,cap,events):
    yield from base_frames(m,lengths,cap,events)
    start=0;previous=None
    for c,size in enumerate(lengths):
        F=lambda x:prefix_id(m,c,x)
        yield ['clause',[-F(0)]];yield ['clause',[F(m)]]
        for x in range(m):
            p=1+x*m+start
            yield ['clause',[-F(x),F(x+1)]]
            yield ['clause',[-p,F(x+1)]]
            yield ['clause',[F(x),p,-F(x+1)]]
        for x in range(m):
            for p in range(start+1,start+size):yield ['clause',[-(1+x*m+p),F(x)]]
        if previous is not None and previous[1]==size:
            pc=previous[0]
            for x in range(m):yield ['clause',[-(1+x*m+start),prefix_id(m,pc,x)]]
        previous=(c,size);start+=size

def metadata(job):
    h=hashlib.sha256();clauses=cards=0;m=job['m']
    for f in frames(m,job['lengths'],job['cap'],job['events']):
        h.update(pack(f)+b'\n');clauses+=f[0]=='clause';cards+=f[0]=='card'
    return dict(variables=m*m+m+len(job['lengths'])*(m+1),primary_variables=m*m+m,
                auxiliary_variables=len(job['lengths'])*(m+1),clauses=clauses,cards=cards,formula_sha256=h.hexdigest())
