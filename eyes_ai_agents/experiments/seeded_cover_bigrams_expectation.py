"""Expected number of freely chosen read sets with a specified count of unsafe heads."""
import itertools,json,math
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


def means(n,k,m):
    r=n-k
    dist={0:1}
    for _ in range(m):
        nxt=Counter()
        for covered,weight in dist.items():
            for new in range(min(r,k-covered)+1):
                old=r-new
                if old<=n-k+covered:
                    nxt[covered+new]+=weight*math.comb(k-covered,new)*math.comb(n-k+covered,old)
        dist=nxt
    choices=math.comb(n,r)
    assert sum(dist.values())==choices**m
    return {k-covered:Fraction(weight,choices**(m-1)) for covered,weight in dist.items()}


if __name__=='__main__':
    n,k,m=5,3,2
    perms=list(itertools.permutations(range(n)));t=Counter();s=0
    for maps in itertools.product(perms,repeat=m):
        for hs in itertools.combinations(range(n),k):
            bad=[h for h in hs if all(row[h] in hs for row in maps)]
            t[len(bad)]+=1
            if len(bad)==1 and any(row[bad[0]]==bad[0] for row in maps):s+=1
    mu=means(n,k,m)
    assert all(Fraction(v,len(perms)**m)==mu[b] for b,v in t.items())
    assert Fraction(s,len(perms)**m)==mu[1]*(1-Fraction(k-1,k)**m)
    mu=means(83,60,3)
    report=dict(expected={i:str(mu[i]) for i in range(3)},approx={i:float(mu[i]) for i in range(3)},
                self_only_plus_strict=float(mu[0]+mu[1]*(1-Fraction(59,60)**3)),scope='Uniform independent labeled permutations on 83 positions. Expectations count read sets, not keys, per row triple. Independent of ciphertext.',
                sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
    print(report['approx'])
