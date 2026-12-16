from phrase_edit import *
Q=Path(__file__)
def patterns(r,a,b):
    return [(i,j)for i in range(a,b) for j in range(i+1,b) if r[i]==r[j]]
def variants(row,start,left,stop):
    want=patterns(row,left,stop)
    tail=row[start:]
    cache={}
    for i in range(stop-start):
        val=tail[i]
        if val in row[left:start]:cache[i]=val
    return want,cache
def draw(row,start,left,stop,desc,rng):
    want,cache=desc
    tail=row[start:];v=[x for j,x in enumerate(tail) if j not in cache]
    for _ in range(100000):
        rng.shuffle(v);it=iter(v)
        r=row[:start]+[cache[j] if j in cache else next(it) for j in range(len(tail))]
        if any(x==y for x,y in zip(r[start-1:],r[start:])):continue
        if patterns(r,left,stop)==want:return r
    raise RuntimeError
def candidates(w,e):
    # Compile necessary tests only where all positions are fixed in the randomization.
    # Require the same within-window equality pattern whenever both endpoints lie in one frozen window.
    def known(i,j):
        return j<87 or 33<=i<=j<96 or 103<=i<=j<200 or 142<=i<=j<209
    r=w+e
    out=[]
    for k in range(8):
        for i,j,z in itertools.product(range(25-k,26),range(57,65-k),range(87,104-k)):
            sites=[(s,k)for s in (i,j,z)]
            g=links(103,34,57,sites,True)
            p=merges(103,118,g)
            if p[25]==p[128]:continue
            bad=False
            for u in range(1,len(r)):
                if u==103:continue
                for v in range(1,u):
                    if v==103 or p[u]!=p[v]:continue
                    for t in range(1,min((103 if u<103 else len(r))-u,(103 if v<103 else len(r))-v)):
                        if p[u+t]!=p[v+t]:break
                        if known(u,u+t) and known(v,v+t) and (r[u]==r[u+t])!=(r[v]==r[v+t]):
                            bad=True;break
                    if bad:break
                if bad:break
            if not bad:out.append((sites,g))
    return out
if __name__=='__main__':
    w,e=D['W1'],D['E2'];rng=random.Random(2212)
    a=variants(w,87,33,96);b=variants(e,97,39,106)
    opts=candidates(w,e);print('live',len(opts),[x[0]for x in opts[:5]],flush=True)
    found=collections.Counter();unique=collections.Counter();suffix=collections.Counter()
    for _ in range(1000):
        x=draw(w,87,33,96,a,rng);y=draw(e,97,39,106,b,rng)
        hits=[str(s)for s,g in opts if compatible(x,y,g)]
        found[len(hits)]+=1
        if len(hits)==1:unique[hits[0]]+=1
        suffix[not mismatch(x,y,91,106,12)]+=1
    print(found,unique.most_common(4),suffix)
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in [C,Q,P]},coordinates='raw W1 87:end E2 97:end, zero based',seed=2212,opts=opts,found=found,unique=unique,suffix=suffix))+'\n')
