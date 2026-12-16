"""Equal-step faro fork tests and an upper bound on head agreement after one switch."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import hashlib
import json
import random
from pathlib import Path

import networkx as nx
from one_break import CORPUS, HERE, BASE, deck, physical, tokens


def relation(prev,a,b,left,right):
    """Both possible lower operations after a single first differing input."""
    def swap(x,y,z):
        return y if x==z else z if x==y else x
    same=True
    opp=True
    matching={}
    for x,y in zip(left,right):
        u,v=swap(x,prev,a),swap(y,prev,b)
        same &= u==v
        if u==prev or v==prev:
            opp &= u==v
        else:
            opp &= u!=v and matching.setdefault(u,v)==v and matching.setdefault(v,u)==u
    return same,opp


@lru_cache(maxsize=100000)
def best_matching(weighted):
    g=nx.Graph()
    g.add_weighted_edges_from(weighted)
    m=nx.max_weight_matching(g)
    return sum(g[a][b]['weight'] for a,b in m)


def bound(x,y):
    zero=sum(a!=b for a,b in zip(x,y))
    best=len(x)+1
    for k,(a,b) in enumerate(zip(x,y)):
        if a==b:
            continue
        weights=Counter(tuple(sorted((i,j))) for i,j in zip(x[k+1:],y[k+1:]) if i!=j)
        optimum=best_matching(tuple(sorted((i,j,v) for (i,j),v in weights.items())))
        errors=sum(i!=j for i,j in zip(x[:k],y[:k]))+len(x)-k-optimum
        best=min(best,errors)
    return zero,None if best>len(x) else best


def scan(rows,raw_start,end,a,b):
    x,y=rows[a],rows[b]
    fork=next(i for i in range(raw_start,end) if x[i]!=y[i])
    stop={}
    for n in range(fork+2,end+1):
        same,opp=relation(x[fork-1],x[fork],y[fork],x[fork+1:n],y[fork+1:n])
        if not same: stop.setdefault('same',n-1)
        if not opp: stop.setdefault('different',n-1)
    scores=[]
    for top in sorted(set(range(83))-{r[raw_start] for r in rows}):
        initial=[top]+[v for v in range(83) if v!=top]
        left=tokens(x[raw_start:end],initial)
        right=tokens(y[raw_start:end],initial)
        scores.append(bound(left,right))
    return dict(fork=fork,end=end,first_contradiction=stop,
                literal_differences=sum(x[t]!=y[t] for t in range(raw_start,end)),
                zero_range=[min(s[0] for s in scores),max(s[0] for s in scores)],
                one_range=[min(s[1] for s in scores if s[1] is not None),
                           max(s[1] for s in scores if s[1] is not None)])


def audit():
    rng=random.Random(1364001)
    p=deck(BASE+179)
    rule=[h%3==1 for h in range(82)]
    for k in range(120):
        # One class switch, with arbitrary within-class head differences too.
        a=[rng.randrange(82) for _ in range(36)]
        fork=rng.randrange(2,15)
        b=a[:]
        for j in range(fork,len(b)):
            if j==fork or rng.randrange(4)==0:
                b[j]=rng.choice([h for h in range(82) if (rule[h]!=rule[a[j]])==(j==fork)])
        ct=physical([a,b],p,rule,True)
        assert physical(ct,p,rule,False)==[a,b]
        tracks=[tokens(r,p) for r in ct]
        zero,one=bound(*tracks)
        assert one<=sum(x!=y for x,y in zip(a,b))
        c=a[:]; c[fork]=b[fork]
        l,r=physical([a,c],p,rule,True)
        assert relation(l[fork-1],l[fork],r[fork],l[fork+1:],r[fork+1:])[1]
        c[fork]=rng.choice([h for h in range(82) if h!=a[fork] and rule[h]==rule[a[fork]]])
        l,r=physical([a,c],p,rule,True)
        assert relation(l[fork-1],l[fork],r[fork],l[fork+1:],r[fork+1:])[0]
        assert sum(x!=y for x,y in zip(c,a))==bound(tokens(l,p),tokens(r,p))[0]
    # Exhaustive six-slot oracle for the single-switch relaxation.
    def mates(rem):
        if not rem:
            yield {}
        else:
            v=min(rem)
            for w in rem-{v}:
                for m in mates(rem-{v,w}):
                    yield {**m,v:w,w:v}
    perfect=list(mates(set(range(6))))
    for _ in range(100):
        x,y=([rng.randrange(6) for _ in range(9)] for _ in range(2))
        costs=[sum(a!=b for a,b in zip(x[:k],y[:k]))+1+
               sum(m[a]!=b for a,b in zip(x[k+1:],y[k+1:]))
               for k in range(9) if x[k]!=y[k] for m in perfect]
        assert bound(x,y)[1]==min(costs,default=None)


def main():
    audit()
    d=json.loads(CORPUS.read_bytes())
    rows=[d['full'][n] for n in d['names']]
    results={}
    for a,b,end in [(0,1,29),(0,1,50),(6,8,25),(6,8,43)]:
        key=f'{d["names"][a]}/{d["names"][b]} through raw {end-1}'
        results[key]=scan(rows,1,end,a,b)
        print(key,results[key],flush=True)
    files=[CORPUS,Path(__file__),HERE/'one_break.py']
    (HERE/'opening_fork.json').write_text(json.dumps(dict(results=results,
        coordinates='zero-based raw; common reset before raw1; end exclusive',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),
        indent=2)+'\n')


if __name__=='__main__':
    main()
