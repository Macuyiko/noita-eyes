"""Free swap bits before each left rotation. Bit masks show required ones and zeros."""
from pathlib import Path
import itertools,json,hashlib
P=Path(__file__);C=P.parents[1]/'data/corpus.json';F=P.with_name('aba_full.json')
D=json.loads(C.read_bytes())['full']
def options(t,h,n=83):
    if h and t+h<n:
        yield t+h,0,0
        return
    u=t+h-n if h else t
    if h:yield u+1,1<<u,0
    for r in range(u+1):
        yield r,(1<<u)-(1<<r),((1<<(r-1)) if r else 0)|((1<<u) if h else 0)
def verify():
    for n in range(3,10):
        for bits in range(1<<(n-1)):
            st=list(range(n))
            for t in range(n):
                for h,c in enumerate(st):
                    assert [r for r,a,b in options(t,h,n) if bits&a==a and not bits&b]==[c]
                if bits>>t&1:st[0],st[1]=st[1],st[0]
                st=st[1:]+st[:1]
def choices(k,i,l,j,start):
    assert D[k][i]==19 and D[l][j]==13
    out={}
    for h in range(83):
        for (r,a,b),(q,c,d) in itertools.product(options(i-start,h),options(j-start,h)):
            if r==q:continue
            if k==l:
                if a&d or b&c:continue
                sig=(a|c,b|d)
            else:sig=(a,b,c,d)
            out.setdefault((r,q),[]).append(sig)
    return out
def longest(x):
    n=0
    while x:n+=1;x&=x>>1
    return n
def cost(rows,r):
    best=100
    for sigs in itertools.product(*(row[r] for row in rows)):
        if len(sigs)==1:combined=sigs[0]
        else:combined=tuple(a|b for a,b in zip(*sigs))
        if any(a&b for a,b in zip(combined[::2],combined[1::2])):continue
        best=min(best,max(map(longest,combined[::2])))
    return best
def main(start,count):
    left=[choices('W1',44+x,'W1',74+x,start) for x in [0,4][:count]]
    right=[choices('W3',26+x,'E3',27+x,start) for x in [0,2][:count]]
    results=[]
    for r in sorted(set.intersection(*(set(row) for row in left+right))):
        x=cost(left,r);y=cost(right,r)
        if max(x,y)<100:results.append([*r,x,y])
    key=next(x['key'] for x in json.loads(F.read_bytes())['results'] if x['job'][0]==start and x['job'][-1]==83)
    ranks=[key['deck'].index(c) for c in (19,13)]
    assert any(z[:2]==ranks and max(z[2:])==14 for z in results)
    print(start,count,len(results),sum(max(z[2:])==14 for z in results),min(z[2] for z in results),min(z[3] for z in results),sorted(set((b-a)%83 for a,b,x,y in results)))
    return results
if __name__=='__main__':
    verify()
    res={str((s,n)):main(s,n) for s in (0,1) for n in (1,2)}
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C,F]},coordinates='raw zero-based. (start, copies) -> [rank19,rank13,min W1 run,min W3/E3 max run]',results=res))+'\n')
