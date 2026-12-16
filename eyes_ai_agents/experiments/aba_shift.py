from pathlib import Path
import itertools,json,hashlib,collections
P=Path(__file__)
C=P.parents[1]/'data/corpus.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
D=json.loads(C.read_bytes())['full']
ks=['W2','W3','E3']
prefix=[6,6,10]
def starts(r):
    return [i for i in range(len(r)-2) if r[i]==r[i+2]]
def hist(r):
    return tuple(sum(x==y for x,y in zip(r,r[t:])) for t in range(1,14))
def orbit(r,g):
    s=starts(r);a=s[0];body=r[:a]+r[a+3:];token=r[a:a+3];base=hist(r)
    for i in range(g,len(r)-2):
        w=body[:i]+token+body[i:]
        if starts(w)!=[i]+s[1:]:continue
        h=hist(w)
        if h[0]:continue
        assert sorted(w)==sorted(r) and w[:g]==r[:g] and w[:i]+w[i+3:]==body
        yield i,w,next((j for j,(x,y) in enumerate(zip(h,base)) if x!=y),len(h))
def arcs(r,i):
    # Outside all three cells of this pivot. Any relative edge fitting in a 23-cell span.
    return {(a-i,b-i) for a in range(max(0,i-20),min(len(r),i+23)) for b in range(a+3,min(len(r),i+23,a+23)) if r[a]==r[b] and not i<=a<=i+2 and not i<=b<=i+2}
def donors(data):
    out=[]
    for anchors in itertools.product(*(starts(r)for r in data)):
        masks=[arcs(r,i)for r,i in zip(data,anchors)]
        for t in range(3):
            for a,b in sorted(masks[(t+1)%3]&masks[(t+2)%3]):
                i,j=a+anchors[t],b+anchors[t]
                if not 0<=i<j<len(data[t]):continue
                out.append((anchors,ks[t],i,j,data[t][i],data[t][j]))
    return out
def feature(r):
    masks=[arcs(r,i)for i in starts(r)]
    return set.union(*masks),[(i,s) for i,s in zip(starts(r),masks)]
def pattern(row):
    return tuple(row.index(c)for c in row)
def exact(ws):
    return len(set(pattern(w) for w in ws))==1
def scan(items,cache):
    # W2 and E3 have one pivot each. W3 has three.
    total=anyhit=inside=full=short=extra=0
    count=collections.Counter()
    for (a,x,_,(A,_)),(c,z,_,(Z,_)) in itertools.product(items[0],items[2]):
        common=A&Z
        total+=len(items[1])
        if not common:continue
        for b,y,_,(Y,variants) in items[1]:
            if not common&Y:continue
            anyhit+=1
            keep=core=tight=literal=False
            for j,m in variants:
                for u,v in common&m:
                    count[u,v]+=1
                    if not u<0<2<v:continue
                    keep=True
                    if v-u<=13:tight=True
                    # Extend the matched nested edge and pivot to any full 23-cell isomorph.
                    for start in range(max(v-22,-min(a,j,c)),min(u,len(x)-23-a,len(y)-23-j,len(z)-23-c)+1):
                        def sig(k,pos,offset,w):
                            key=k,pos,offset
                            if key not in cache:cache[key]=pattern(w[offset:offset+23])
                            return cache[key]
                        if sig(0,a,a+start,x)==sig(1,b,j+start,y)==sig(2,c,c+start,z):
                            core=True
                            if len({x[a+3],y[j+3],z[c+3]})<3:literal=True
            inside+=keep;full+=core;short+=tight;extra+=literal
    return dict(sizes=list(map(len,items)),total=total,any_edge=anyhit,nested=inside,nested13=short,window23=full,window23_next_literal=extra)
if __name__=='__main__':
    data=[D[k] for k in ks]
    assert [starts(D[k]) for k in D if starts(D[k])]==[[21],[27],[26,76,94]]
    assert exact([r[i:i+23] for r,i in zip(data,[12,17,18])])
    obs=donors(data)
    print(obs)
    # Constructed three-copy plus arbitrary renaming with a novel return at +7.
    fake=[[((i+off)*f)%83 for i in range(40)]for off,f in [(1,3),(4,7),(9,17)]]
    for r in fake:r[12]=r[10];r[17]=r[8]
    calls=donors(fake)
    assert len(calls)==3 and all(i==8 and j==17 and x==y for a,k,i,j,x,y in calls)
    opts=[[(i,w,h,feature(w)) for i,w,h in orbit(r,g)] for r,g in zip(data,prefix)]
    res={};cache={}
    for h in (2,4,8,12,13):
        for same in (False,True):
            subset=[[o for o in pool if o[2]>=h and (not same or o[0]//26==starts(r)[0]//26)] for pool,r in zip(opts,data)]
            r=scan(subset,cache);print(h,same,r)
            assert r['window23']>=1
            res[str((h,same))]=r
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in [P,C]},coordinates='raw zero-based header-inclusive W2 W3 E3 full, [12,35) [17,40) [18,41) retrospective',calls=obs,controlsha=sha(json.dumps(fake).encode()),placements=[[i for i,*_ in q] for q in opts],results=res))+'\n')
