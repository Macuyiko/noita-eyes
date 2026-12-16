"""Size of the largest universally no-double chart containing a used subset."""
from math import comb
from itertools import combinations,accumulate
from collections import Counter
from model import HERE,json

def counts(n,k):
    extra=n-2*k
    result={}
    for odd in range(1,min(extra,k)+1,2):
        pairs=(extra-odd)//2
        ways=comb(k,odd)*comb(k-1+pairs,k-1)*n
        assert ways%k==0
        result[(n-odd)//2]=ways//k
    assert sum(result.values())==n*comb(n-k,k)//(n-k)
    return result

def classification(n,points):
    xs=sorted(points)
    gaps=[(b-a)%n or n for a,b in zip(xs,xs[1:]+xs[:1])]
    assert min(gaps)>=2
    o=sum(g%2 for g in gaps)
    return sum(g//2 for g in gaps),o

def tiny():
    tested=0
    for n in range(5,16,2):
        legal=[s for s in range(1,1<<n) if not s&(((s<<1)|(s>>(n-1)))&((1<<n)-1))]
        # Compute maximum legal superset independently by downward subset DP.
        best=[-1]*(1<<n)
        for s in reversed(legal):
            best[s]=max([s.bit_count()]+[best[s|(1<<i)] for i in range(n) if not(s>>i&1)])
        observed=Counter()
        for s in legal:
            points=[i for i in range(n) if s>>i&1]
            top,o=classification(n,points)
            assert best[s]==top
            observed[len(points),top]+=1
            # Select the endpoints of the odd gaps. The intervening gaps are even.
            starts=[p for i,p in enumerate(points) if ((points[(i+1)%len(points)]-p)%n or n)%2]
            assert len(starts)==o and classification(n,starts)==(top,o)
            tested+=1
        for k in range(1,n//2+1):
            assert counts(n,k)=={m:v for (j,m),v in observed.items() if j==k}
    return tested

if __name__=='__main__':
    result={k:counts(83,k) for k in range(1,42)}
    evidence=dict(tiny_independent_sets=tiny(),size83=result)
    (HERE/'extension.json').write_text(json.dumps(evidence,indent=2))
    print(result[37],sum(result[37].values()),evidence['tiny_independent_sets'])
