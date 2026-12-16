"""For a shared deck at any collection of starts, two reads bound row distance."""
from pathlib import Path
import sys,hashlib,json,random,itertools
P=Path(__file__)
sys.path.insert(0,str(P.parents[1]))
from eyes import load_corpus,parse_transcription
def digest(o):return hashlib.sha256(json.dumps(o).encode()).hexdigest()
def bound(rr):
    A={r[0] for r in rr}
    B={r[1] for r in rr if len(r)>1}
    hit=A&B
    graph={x:set() for x in A}
    for r in rr:
        if len(r)>1 and r[1] in A:
            x,y=r[:2];graph[x].add(y);graph[y].add(x)
    dp={0:{}}
    used=set()
    for x in sorted(A):
        if x in used:continue
        color={x:0};stack=[x]
        while stack:
            k=stack.pop()
            for v in graph[k]:
                if v not in color:
                    color[v]=1-color[k];stack.append(v)
                elif color[v]==color[k]:return dict(first=len(A),cross=len(hit),odd=True)
        used.update(color)
        nxt={}
        for f in (0,1):
            c={k:v^f for k,v in color.items()}
            for n,m in dp.items():nxt[n+sum(c[k] for k in c if k in hit)]=m|c
        dp=nxt
    n=min(dp,key=lambda n:max(n,len(hit)-n))
    d=max(n,len(hit)-n)
    result=dict(first=len(A),second=len(B),cross=len(hit),lower=2*d,odd=False)
    # Construct at K=37 whenever both rows can share all noncrossing second labels.
    k=37;allslots=set(range(83));extra=sorted(allslots-A-B)
    if len(A)>k or len(extra)<k-len(A) or len(B-A)>k-d:return result
    H=A|set(extra[:k-len(A)])
    f=dp[n]|{x:0 for x in H-A}
    S=(B-A)|set(sorted(allslots-H-B)[:k-d-len(B-A)])
    if len(S)!=k-d:return result
    X=[sorted(x for x in hit if f[x]!=i) for i in range(2)]
    fill=iter(sorted(allslots-H-S))
    if len(allslots-H-S)<2*d-len(hit):return result
    for v in X:v.extend(next(fill) for _ in range(d-len(v)))
    first=sorted(S)+X[0]+sorted(allslots-S-set(X[0]))
    dest=sorted(H)+sorted(allslots-H)
    a=[dest[first.index(i)] for i in range(83)]
    b=a[:]
    for x,y in zip(*X):b[x],b[y]=b[y],b[x]
    assert sum(x!=y for x,y in zip(a,b))==2*d
    assert sorted(a)==sorted(b)==list(range(83))
    assert all((a,b)[f[x]][x] not in H for x in H)
    for r in rr:
        x=r[0];assert x in H
        if len(r)>1:assert (a,b)[f[x]][r[1]] in H
    key=[sorted(H),sorted(f.items()),a,b]
    result.update(witness37=key,key_hash=digest(key))
    return result
def main():
    rows=load_corpus();parsed,coords=parse_transcription();assert rows==parsed
    for name in rows:
        pairs=[min(i for i,j in tri)//2 for tri in coords[name]]
        assert all(t//26==p for t,p in enumerate(pairs))
    results=[]
    for h in (0,1):
        for shift in range(26):
            rr=[]
            for row in rows.values():
                cuts=[h]+[i for i in range(h+1,len(row)) if i%26==shift]+[len(row)]
                rr.extend(row[i:j] for i,j in zip(cuts,cuts[1:]))
            assert sum(map(len,rr))==1036-9*h
            res=bound(rr)
            results.append(dict(h=h,shift=shift,**res))
        print(h,[(r['first'],r['cross'],r.get('lower'),'witness37' in r) for r in results[-26:]])
    clock=[]
    for t in range(136):
        rs={k:r[t:t+2] for k,r in rows.items() if len(r)>t}
        res=bound(rs.values())
        if res.get('lower',100)>3:clock.append([t,res.get('lower'),rs])
    print(clock)
    rng=random.Random(2124)
    keys=[]
    for n in range(2,20):
        for j in range(10):
            H=set(rng.sample(range(83),37))
            perm=rng.sample(range(83),83)
            a=dict(zip(sorted(H),rng.sample(sorted(set(range(83))-H),37)))
            a.update(zip(sorted(set(range(83))-H),sorted(set(range(83))-set(a.values()))))
            a=[a[x] for x in range(83)]
            b=a[:]
            for i in range(n):b[perm[i]]=a[perm[(i+1)%n]]
            f={x:rng.randrange(2) if b[x] not in H else 0 for x in H}
            rr=[[x,y] for x in H for y in range(83) if (a,b)[f[x]][y] in H]
            assert bound(rr)['lower']<=n
            keys.append(digest([a,b,sorted(f.items())]))
    paths=[P,P.parents[1]/'data/corpus.json',P.parents[1]/'eyes.py',P.parents[1]/'data/raw/messages.txt']
    P.with_suffix('.json').write_text(json.dumps(dict(results=results,column_tests=clock,plant_hashes=keys,seed=2124,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in paths},coordinates="Raw zero based header inclusive, first two cells per chunk if present; 26-step starts after h, exposed. Column tests at synchronized pre-read states.")))
if __name__=='__main__':main()
