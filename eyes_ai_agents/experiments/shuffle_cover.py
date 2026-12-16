"""Can a frozen class-shuffle table prevent every double on K readable slots?"""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import warnings
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195


def draws(seed):
    a=[seed]
    for _ in range(30):
        a.append(16807*a[-1]%2147483647)
    a.extend(a[:3])
    while True:
        a.append((a[-31]+a[-3])&0xffffffff)
        if len(a)>344:
            yield a[-1]>>1


def table(seed,n,m):
    stream=draws(seed)
    rows=[]
    for _ in range(m):
        p=list(range(n))
        for i in reversed(range(1,n)):
            j=next(stream)%(i+1)
            p[i],p[j]=p[j],p[i]
        rows.append(p)
    return rows


def cover(rows,k,cap,redundancy=False):
    n=len(rows[0])
    clauses=[[h+1,*[row[h]+1 for row in rows]] for h in range(n)]
    limit=CardEnc.atmost(list(range(1,n+1)),n-k,encoding=EncType.totalizer)
    if redundancy:
        extra=[]
        top=limit.nv
        for clause in clauses.copy():
            for size in range(2,len(clause)+1):
                top+=1
                extra.append(top)
                for subset in itertools.combinations(clause,size):
                    clauses.append([*(-x for x in subset),top])
        budget=(len(rows)+1)*(n-k)-n
        if budget<0:
            return 'no',None
        clauses.extend(CardEnc.atmost(extra,budget,top_id=top,encoding=EncType.seqcounter).clauses)
    with Cadical195(bootstrap_with=clauses+limit.clauses) as solver:
        solver.conf_budget(cap)
        sat=solver.solve_limited()
        if sat:
            reserve={x-1 for x in solver.get_model() if 0<x<=n}
            assert len(reserve)<=n-k
            assert all(h in reserve or any(p[h] in reserve for p in rows) for h in range(n))
            return 'yes',sorted(reserve)
        return ('no' if sat is False else 'cap'),None


def expected(n,k,m):
    r=n-k
    dp={0:1}
    for _ in range(m):
        new=Counter()
        for used,count in dp.items():
            for j in range(min(k-used,r)+1):
                new[used+j]+=count*math.comb(k-used,j)*math.comb(r+used,r-j)
        dp=new
    total=math.comb(n,r)
    return dp[k]/total**m,total*dp[k]/total**m


def integer_cover(rows,k):
    n=len(rows[0])
    a=np.zeros((n+1,n))
    a[-1]=1
    for row in [list(range(n)),*rows]:
        a[np.arange(n),row]=1
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        result=milp(np.zeros(n),integrality=np.ones(n),bounds=Bounds(0,1),
                    constraints=LinearConstraint(a,[1]*n+[0],[np.inf]*n+[n-k]),
                    options={'time_limit':12.,'threads':1})
    if result.x is not None:
        r={i for i,x in enumerate(result.x) if x>0.5}
        assert len(r)<=n-k and all(h in r or any(p[h] in r for p in rows) for h in range(n))
        return 'yes',sorted(r)
    return ('no' if result.status==2 else 'cap'),None


def trial(seed):
    rows=table(seed,83,3)
    first,_=cover(rows,60,15000)
    second,r=cover(rows,60,15000,True)
    status,r=integer_cover(rows,60) if second=='cap' else (second,r)
    return seed,dict(initial=first,overlap=second,status=status,reserve=r,
                     key_sha256=hashlib.sha256(bytes(itertools.chain.from_iterable(rows))).hexdigest())


def checks():
    assert list(itertools.islice(draws(1),3))==[1804289383,846930886,1681692777]
    for seed in range(1,41):
        n=8
        rows=table(seed,n,3)
        k=4+seed%3
        brute=any(all(h in s or any(p[h] in s for p in rows) for h in range(n))
                  for s in itertools.combinations(range(n),n-k))
        assert cover(rows,k,20000)[0]==('yes' if brute else 'no')
        assert cover(rows,k,20000,True)[0]==('yes' if brute else 'no')
        assert integer_cover(rows,k)[0]==('yes' if brute else 'no')
    rng=random.Random(1390)
    for _ in range(8):
        lab=rng.sample(range(83),83)
        rows=[]
        for i in range(3):
            p=list(range(83))
            for a,b in zip(lab[20*i:20*i+20],rng.sample(lab[60:],20)):
                p[a],p[b]=p[b],p[a]
            rows.append(p)
        assert cover(rows,60,30000)[0]=='yes'
        assert cover(rows,60,30000,True)[0]=='yes'
        assert integer_cover(rows,60)[0]=='yes'


if __name__=='__main__':
    checks()
    root=Path(__file__).resolve().parents[1]
    corpus=root/'data/corpus.json'
    panels=json.loads(corpus.read_text())['full']
    assert len(set(itertools.chain.from_iterable(panels.values())))==83
    assert all(a!=b for row in panels.values() for a,b in zip(row,row[1:]))
    offsets=random.Random(1390).sample(range(604800),128)
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=dict(pool.map(trial,[1569283200+off for off in offsets]))
    counts=Counter(r['status'] for r in results.values())
    print(counts,expected(83,60,3))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,counts=dict(counts),
        independent_rows=expected(83,60,3),coordinates='all nine panels, zero-based header-inclusive; only alphabet size and absence of doubles used',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))})))
