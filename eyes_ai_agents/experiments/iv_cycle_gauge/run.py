import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()

def partitions(n,lo=1):
    if n==0:yield []
    for x in range(lo,n+1):
        for tail in partitions(n-x,x):yield [x]+tail

def key(lengths,q,S):
    starts=[];b=0
    for n in lengths:starts.append(b);b+=n
    m=len(q);h=[None]*m
    for n in sorted(set(lengths)):
        old=[]
        for size,b in zip(lengths,starts):
            if size==n:
                tokens=[x for x,p in enumerate(q) if b<=p<b+n];x=min(tokens)
                old.append((x,b,q[x]-b))
        old.sort()
        destinations=[b for size,b in zip(lengths,starts) if size==n]
        for (_,b,j),dest in zip(old,destinations):
            for k in range(n):h[b+k]=dest+(k-j)%n
    return h,[h[p] for p in q],sorted(h[p] for p in S)

def main():
    rolling=hashlib.sha256();count=0;examples=[]
    for m in range(1,6):
        for lengths in partitions(m):
            R=[];b=0
            for n in lengths:R.extend(b+(j+1)%n for j in range(n));b+=n
            for q in itertools.permutations(range(m)):
                for bits in range(1<<m):
                    S=[p for p in range(m) if bits>>p&1];h,qq,SS=key(lengths,q,S)
                    assert sorted(h)==sorted(qq)==list(range(m)) and len(S)==len(SS)
                    assert all(h[R[p]]==R[h[p]] for p in range(m))
                    b=0;last={}
                    for n in lengths:
                        xs=[x for x,p in enumerate(qq) if b<=p<b+n]
                        assert qq[min(xs)]==b and (n not in last or last[n]<min(xs));last[n]=min(xs);b+=n
                    old=list(q);new=qq[:]
                    for t in range(2*m+1):
                        assert [p in S for p in old]==[p in SS for p in new]
                        old=[R[p] for p in old];new=[R[p] for p in new]
                    rolling.update(pack([lengths,list(q),S,h,qq,SS])+b'\n');count+=1
            examples.append([lengths,*key(lengths,list(reversed(range(m))),[0])])
    assert count==28962
    R=[1,2,0];h=[1,0,2];q=[0,1,2];S=[0]
    assert any(h[R[p]]!=R[h[p]] for p in range(3))
    assert (R[q[2]] in S)!=(R[h[q[2]]] in [h[p] for p in S])
    hh,qq,SS=key([3],[1,2,0],[1]);assert SS!=[1]
    assert [(p in [1]) for p in [1,2,0]]!=[(p in [1]) for p in qq]
    out=dict(status='COMPLETE_CYCLE_GAUGE_VALIDATION',cases=count,receipt_sha256=rolling.hexdigest(),examples=examples,
             negatives=2,native_calls=0,actual_fits=0,coordinates='zero-based model token/slot indices, not ciphertext coordinates',
             proof='hR=Rh => R^t(hq(x))=h(R^t(q(x))); membership in hS iff original membership in S. Per-cycle rotations and equal-size block permutations commute with R. Every q has unique least token on each cycle, so construction always exists.',
             bindings={p.name:sha(p) for p in [P/'PROTOCOL.md',Path(__file__)]})
    (P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='examples'}))
if __name__=='__main__':main()
