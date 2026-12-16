import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()

def partition(n):
    # Enumerate count vectors of part sizes, independently of producer recursion.
    result=[]
    for amounts in itertools.product(*(range(n//j+1) for j in range(1,n+1))):
        if sum(j*k for j,k in enumerate(amounts,1))==n:result.append([j for j,k in enumerate(amounts,1) for _ in range(k)])
    return sorted(result)

def canonical(lengths,q,S):
    inverse=[q.index(p) for p in range(len(q))];words=[];b=0
    for n in lengths:
        word=inverse[b:b+n];j=word.index(min(word));word=word[j:]+word[:j];words.append((n,word));b+=n
    words.sort(key=lambda v:(v[0],v[1][0]));flatten=[x for n,w in words for x in w]
    qq=[flatten.index(x) for x in range(len(q))];h=[qq[inverse[p]] for p in range(len(q))]
    return h,qq,sorted(h[p] for p in S)

def main():
    r=json.loads((P/'report.json').read_text())
    for p,h in r['bindings'].items():assert sha(P/p)==h
    rolling=hashlib.sha256();count=0;examples=[]
    for m in range(1,6):
        for lengths in partition(m):
            R=[];b=0
            for n in lengths:R.extend(list(range(b+1,b+n))+[b]);b+=n
            for q0 in itertools.permutations(range(m)):
                q=list(q0)
                for bits in range(1<<m):
                    S=[p for p in range(m) if bits>>p&1];h,qq,SS=canonical(lengths,q,S)
                    assert sorted(h)==sorted(qq)==list(range(m)) and len(S)==len(SS)
                    assert all(h[R[p]]==R[h[p]] for p in range(m))
                    for x in range(m):
                        old,new=q[x],qq[x]
                        for t in range(2*m+1):assert (old in S)==(new in SS);old,new=R[old],R[new]
                    rolling.update(pack([lengths,q,S,h,qq,SS])+b'\n');count+=1
            examples.append([lengths,*canonical(lengths,list(reversed(range(m))),[0])])
    assert count==r['cases']==28962 and rolling.hexdigest()==r['receipt_sha256'] and examples==r['examples']
    assert r['negatives']==2 and r['native_calls']==r['actual_fits']==0
    # Both original failure conditions checked through concrete membership.
    R=[1,2,0];h=[1,0,2];assert h[R[2]]!=R[h[2]] and (R[2] in [0])!=(R[h[2]] in [1])
    hh,qq,SS=canonical([3],[1,2,0],[1]);assert SS==[0] and [p in [1] for p in [1,2,0]]!=[p in [1] for p in qq]
    out=dict(status='PASS_CYCLE_GAUGE_AUDIT',cases=count,receipt_sha256=rolling.hexdigest(),negative_cases=2,native_calls=0,actual_fits=0,
             report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Coordinate-gauge preservation only; no key recovery, cycle inference, cipher exclusion or solution.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
