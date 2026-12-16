"""Three +5 length changes with common first-branch and repeated passage. No deck fitting."""
from pathlib import Path
import json,itertools,hashlib,collections,random
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
def merges(a,b,groups):
    parent=list(range(a+b))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for u,v,n in groups:
        for i in range(n):
            x=root(u+i);y=root(v+i)
            if x!=y:parent[x]=y
    return [root(x)for x in range(a+b)]
def compatible(w,e,groups,detail=False):
    a=len(w);n=a+len(e);r=w+e
    pt=merges(a,len(e),groups)
    if pt[25]==pt[a+25]:return False
    # Compare every maximal equal substring, including within a panel.
    idx=collections.defaultdict(list)
    for i,x in enumerate(pt):
        if i in (0,a):continue
        for j in idx[x]:
            if j not in (1,a+1) and i not in (1,a+1) and pt[i-1]==pt[j-1]:continue
            f={};g={}
            for t in range(min((a if j<a else n)-j,(a if i<a else n)-i)):
                if pt[i+t]!=pt[j+t]:break
                u,v=r[i+t],r[j+t]
                if f.setdefault(u,v)!=v or g.setdefault(v,u)!=u:return False
        idx[x].append(i)
    return True
def links(a,lo,hi,sites,repeat):
    groups=[(1,a+1,24),(lo,lo+30,hi-lo),(lo,a+lo+5,hi-lo),(lo,a+lo+40,hi-lo)]
    prev=1
    for i,(s,k) in enumerate(sites):
        groups.append((prev,a+prev+5*i,s-prev))
        if i and repeat:
            groups.extend([(s,sites[0][0],k),(a+s+5*i,a+sites[0][0],k+5)])
        prev=s+k
    groups.append((prev,a+prev+15,a-prev))
    return groups
def mismatch(w,e,x,y,n):
    f={};g={}
    for i in range(n):
        u,v=w[x+i],e[y+i]
        if f.setdefault(u,v)!=v or g.setdefault(v,u)!=u:return True
    return False
def solve(w,e,lo,hi,repeat):
    a=len(w);assert len(e)==a+15
    parts=[]
    for i,(l,r) in enumerate([(1,lo),(hi,lo+30),(hi+30,a)]):
        parts.append([(s,k) for s in range(l,r+1)for k in range(r-s+1) if i or s<=25<=s+k])
    cnt=valid=0;best=None;keys=[];by=collections.Counter()
    for sites in itertools.product(*parts):
        if repeat and len({k for _,k in sites})>1:continue
        cnt+=1
        if any(mismatch(w,e,sites[i][0]+sites[i][1],sites[i][0]+sites[i][1]+5*(i+1),(sites[i+1][0] if i<2 else a)-sites[i][0]-sites[i][1])for i in range(3)):continue
        g=links(a,lo,hi,sites,repeat)
        if not compatible(w,e,g):continue
        valid+=1;size=sum(k for _,k in sites);by[size]+=1
        if best is None or size<best:best=size;keys=[]
        if size==best:keys.append(sites)
    return dict(total=cnt,valid=valid,best=best,keys=keys,hist=by)
def controls():
    rng=random.Random(2212)
    for k in range(6):
        x=[0]*k;y=[1]*(k+5);core=rng.choices(range(2,27),k=30-k)
        start=rng.choices(range(2,27),k=24);tail=rng.choices(range(2,27),k=18-k)
        rows=[[0]+start+(v+core)*2+v+tail for v in (x,y)]
        maps=[rng.sample(range(83),83) for _ in range(27)]
        root=rng.sample(range(83),83)
        def enc(row):
            z=root;out=[0]
            for u in row[1:]:
                out.append(z[u]);z=[z[j] for j in maps[u]]
            return out
        w,e=map(enc,rows)
        sites=[(25,k),(55,k),(85,k)]
        assert compatible(w,e,links(103,34,55,sites,True))
        assert not mismatch(w,e,1,1,24)
        yield hashlib.sha256(json.dumps([rows,maps,root]).encode()).hexdigest()
if __name__=='__main__':
    checks=list(controls());out={}
    for l,h in [(32,57),(34,57),(40,49)]:
        for repeat in (True,False):
            if l==40 and not repeat:continue
            r=solve(D['W1'],D['E2'],l,h,repeat)
            print(l,h,repeat,r['total'],r['valid'],r['best'],len(r['keys']),r['keys'][:3],flush=True)
            out[str((l,h,repeat))]=r
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [C,P]},coordinates='raw zero-based W1 and E2 bodies through end, intervals half-open',controls=checks,results=out))+'\n')
