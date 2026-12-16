import itertools,json,math,os,random,warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from pair_seed_calendar import rng,shuffled

HERE=Path(__file__).parent
PRIOR=HERE/'shuffle_cover.json'
SRC=HERE.parent/'data/corpus.json'


def layout(rows,k,budget,loops=False,cap=20):
    n=len(rows[0])
    eligible=[i for i in range(n) if not loops or any(p[i]==i for p in rows)]
    m=n+len(eligible)
    a=np.zeros((n+2,m))
    for h in range(n):
        for slot in {h,*(p[h] for p in rows)}:a[h,slot]=1
    for j,h in enumerate(eligible):a[h,n+j]=1
    a[n,:n]=1
    a[n+1,n:]=1
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        r=milp(np.zeros(m),integrality=np.ones(m),bounds=Bounds(0,1),
               constraints=LinearConstraint(a,[1]*n+[n-k,0],[np.inf]*n+[n-k,budget]),
               options={'time_limit':cap,'threads':1})
    if r.x is None:return {'status':'no' if r.status==2 else 'unknown'}
    reserve={i for i in range(n) if r.x[i]>0.5}
    assert len(reserve)==n-k
    classes={};bad=[]
    for h in sorted(set(range(n))-reserve):
        options=[j for j,p in enumerate(rows) if p[h] in reserve]
        if not options and loops:options=[j for j,p in enumerate(rows) if p[h]==h]
        c=options[0] if options else 0
        classes[h]=c
        if rows[c][h] not in reserve:bad.append([h,rows[c][h]])
    assert len(bad)<=budget and (not loops or all(h==g for h,g in bad))
    # An immediate repeat depends only on the two inputs, for every starting deck.
    assert sorted(bad)==[[h,g] for h,c in classes.items() for g in classes if rows[c][h]==g]
    return dict(status='yes',reserve=sorted(reserve),classes=classes,bad=bad)


def tiny():
    rng0=random.Random(2040)
    for _ in range(32):
        n=8;k=rng0.randrange(4,8)
        rows=[rng0.sample(range(n),n) for _ in range(3)]
        for loops in (False,True):
            for budget in (1,2):
                valid=False
                for hs in itertools.combinations(range(n),k):
                    bad=[h for h in hs if all(row[h] in hs for row in rows)]
                    if len(bad)<=budget and (not loops or all(any(row[h]==h for row in rows) for h in bad)):
                        valid=True;break
                assert (layout(rows,k,budget,loops)['status']=='yes')==valid


def job(item):
    seed,prev=item;s=rng(seed)
    rows=[shuffled(83,s) for _ in range(3)]
    assert sha256(bytes(itertools.chain.from_iterable(rows))).hexdigest()==prev['key_sha256']
    if prev['status']=='yes':return seed,{'strict':True}
    out={}
    out['self1']=layout(rows,60,1,True)
    if out['self1']['status']=='yes':
        out['any1']=out['self1']
    else:out['any1']=layout(rows,60,1)
    if out['any1']['status']!='yes':out['any2']=layout(rows,60,2)
    return seed,out


def probability(lengths,bad,k=60):
    # Uniform independent inputs. Last-head counts evolve exactly after removing bad transitions.
    product=1
    denominator=1
    for length in lengths:
        last=[1]*k
        for _ in range(1,length):
            total=sum(last)
            new=[total]*k
            for h,g in bad:new[g]-=last[h]
            last=new
        product*=sum(last);denominator*=k**length
    return product/denominator


if __name__=='__main__':
    tiny()
    prior=json.loads(PRIOR.read_bytes())['results']
    lengths=[len(row) for row in json.loads(SRC.read_bytes())['full'].values()]
    with ProcessPoolExecutor(max_workers=12) as pool:
        out={}
        for i,(seed,r) in enumerate(pool.map(job,[(int(k),v) for k,v in prior.items()]),1):
            out[seed]=r
            if i%32==0:print(i,flush=True)
    stats={key:dict(Counter(r[key]['status'] for r in out.values() if key in r)) for key in ('self1','any1','any2')}
    probs={str(b):probability(lengths,b) for b in ([[0,0]],[[0,1]],[[0,1],[2,3]])}
    print(stats,probs)
    report=dict(results=out,stats=stats,iid_zero_double=probs,gates=128,coordinates='All nine full raw0 panels. No PT identity, alphabet spelling, or root order constraints. Exactly 60 heads chosen freely, three glibc-generated class permutations. Previously exposed full lengths only for iid probabilities.',hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,PRIOR,HERE/'pair_seed_calendar.py',Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
