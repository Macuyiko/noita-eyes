from w3_ordinary_source import *
from numba import njit
from itertools import product
P=Path(__file__)
@njit
def valid(z,lo,edges,n,cut):
    # For CT repeats, rank of character + time is constant in one segment.
    g=np.arange(83);d=np.zeros(83,np.int64);used=np.zeros(83,np.uint8)
    for i,j in edges:
        if i<cut<=j:continue
        a=z[lo+i];b=z[lo+j];x=g[a];y=g[b];diff=(d[a]+i-j-d[b])%83
        if x==y:
            if diff:return False
        else:
            for t in range(83):
                if g[t]==y:
                    g[t]=x;d[t]=(d[t]+diff)%83
    for i in range(n):
        a=z[lo+i]
        if used[a]:continue
        used[a]=1
        for b in range(83):
            if a!=b and g[a]==g[b] and d[a]==d[b]:return False
    return True
@njit
def fast(z,y,edges):
    n=len(y);out=[];counts=np.zeros(4,np.int64)
    for lo in range(len(z)-n+1):
        counts[0]+=1
        w=z[lo:lo+n]
        if w.max()>=83:
            q=np.unique(w)
            if len(q)>83:continue
            w=np.searchsorted(q,w)
        counts[1]+=1
        # A first inconsistent repeat rejects every cut following it.
        g=np.arange(83);d=np.zeros(83,np.int64)
        last=n
        for i,j in edges:
            a=w[i];b=w[j];x=g[a];v=g[b];diff=(d[a]+i-j-d[b])%83
            if x==v:
                if diff:last=j;break
            else:
                for t in range(83):
                    if g[t]==v:g[t]=x;d[t]=(d[t]+diff)%83
        q=np.arange(83);e=np.zeros(83,np.int64)
        first=1
        for l in range(len(edges)-1,-1,-1):
            i,j=edges[l];a=w[i];b=w[j];x=q[a];v=q[b];diff=(e[a]+i-j-e[b])%83
            if x==v:
                if diff:
                    # All included edges have start >= minimum seen start.
                    first=1+np.min(edges[l:,0]);break
            else:
                for t in range(83):
                    if q[t]==v:q[t]=x;e[t]=(e[t]+diff)%83
        if first>last:continue
        counts[2]+=1
        passed=False
        for cut in range(first,last+1):
            if valid(w,0,edges,n,cut):
                out.append((lo,cut));passed=True
        counts[3]+=passed
    return counts,out
def edges_for(y):
    last={};edges=[]
    for i,c in enumerate(y):
        if c in last:edges.append((last[c],i))
        last[c]=i
    return np.array(edges,dtype=np.int64).reshape(-1,2)
def oracle(w,y,cut):
    # Independent graph walk, check every pair within a segment.
    g={}
    for i,c in enumerate(y):
        g.setdefault(w[i],[])
        for j in range(i):
            if j<cut<=i or y[j]!=c:continue
            g[w[i]].append((w[j],i-j));g[w[j]].append((w[i],j-i))
    seen=set()
    for x in g:
        if x in seen:continue
        q=[x];d={x:0}
        for u in q:
            for v,a in g[u]:
                b=(d[u]+a)%83
                if v not in d:d[v]=b;q.append(v)
                if d[v]!=b:return False
        if len(set(d.values()))!=len(d):return False
        seen.update(q)
    return True
def plants():
    rng=random.Random(2122)
    src=files[2].read_text()
    controls=[]
    for k,row in data.items():
        n=len(row)-1
        for cut in [1,n//2,n]:
            a=rng.randrange(len(src)-n-40);s=src[a:a+n+40];w=s[20:20+n]
            heads=dict(zip(sorted(set(w)),rng.sample(range(83),len(set(w)))))
            decks=[rng.sample(range(83),83) for _ in range(2)]
            y=[decks[i>=cut][(heads[c]+i)%83] for i,c in enumerate(w)]
            _,hits=fast(enc(s),np.array(y),edges_for(y))
            assert (20,cut) in hits
            for off in [19,20]:
                expected=[i for i in range(1,n+1) if oracle(s[off:off+n],y,i)]
                assert expected==[i for x,i in hits if x==off]
            controls.append([k,a,cut,sha256(bytes(y)).hexdigest(),len(hits)])
    return controls
def main():
    ctrl=plants();print('controls',len(ctrl),flush=True)
    records=[]
    for lang,space,fs in sources(98):
        for rev in [False,True]:
            fields=[(k,enc(s[::-1] if rev else s)) for k,s in fs]
            for k,row in data.items():
                y=np.array(row[1:]);edges=edges_for(y);count=np.zeros(4,np.int64);poss=[]
                for name,z in fields:
                    if len(z)<len(y):continue
                    c,hits=fast(z,y,edges);count+=c
                    poss.extend((name,a,b) for a,b in hits)
                records.append(dict(language=lang,spaces=space,reverse=rev,panel=k,counts=count.tolist(),possible=poss))
        print(lang,space,sum(r['counts'][3] for r in records[-18:]),flush=True)
    paths=files+[P]
    P.with_suffix('.json').write_text(json.dumps(dict(records=records,controls=ctrl,seed=2122,coordinates='raw zero-based header inclusive, body [1:end). Cut is number of body reads before fresh deck. Source offset in oriented normalized field.',hashes={str(p.relative_to(base.parent)):sha256(p.read_bytes()).hexdigest() for p in paths})))
if __name__=='__main__':main()
