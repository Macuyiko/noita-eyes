"""Lazy exact feasibility for a common root, three shared rows and at most two unsafe bigrams."""
import itertools,json,time,warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from scipy.sparse import coo_matrix
from pair_seed_calendar import rng,shuffled

HERE=Path(__file__).parent
SRC=HERE.parent/'data/corpus.json'
PREV=HERE/'seeded_cover_missing_bigrams.json'


def model(rows,k,budget,cuts,limit):
    n=len(rows[0]);active=sorted({h for path,last in cuts for h,c in path})
    classes={(h,c):2*n+3*j+c for j,h in enumerate(active) for c in range(3)}
    m=2*n+3*len(active)
    ix=[];jx=[];coef=[];lower=[];upper=[]
    def add(terms,lo,hi):
        i=len(lower)
        for j,v in terms:ix.append(i);jx.append(j);coef.append(v)
        lower.append(lo);upper.append(hi)
    add([(h,1) for h in range(n)],n-k,n-k)
    add([(n+h,1) for h in range(n)],0,budget)
    for h in range(n):
        add([(v,1) for v in {h,*(row[h] for row in rows)}]+[(n+h,1)],1,np.inf)
    for h in active:
        add([(h,1)]+[(classes[h,c],1) for c in range(3)],1,1)
        for c,row in enumerate(rows):
            add([(classes[h,c],1),(row[h],-1),(n+h,-1)],-np.inf,0)
    for path,last in cuts:
        # All choices made along this known trace imply last is readable.
        add([(classes[h,c],1) for h,c in path]+[(last,1)],-np.inf,len(path))
    a=coo_matrix((coef,(ix,jx)),shape=(len(lower),m)).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        res=milp(np.zeros(m),integrality=np.ones(m),bounds=Bounds(0,1),
                 constraints=LinearConstraint(a,lower,upper),options={'threads':1,'time_limit':limit})
    if res.x is None:return ('no' if res.status==2 else 'unknown'),None
    reserve={h for h in range(n) if res.x[h]>.5}
    assert len(reserve)==n-k
    tab={}
    for h in set(range(n))-reserve:
        if h in active:tab[h]=next(c for c in range(3) if res.x[classes[h,c]]>.5)
        else:tab[h]=next((c for c,row in enumerate(rows) if row[h] in reserve),0)
    assert sum(rows[c][h] not in reserve for h,c in tab.items())<=budget
    return 'yes',tab


def check(rows,root,panels,k,budget,cap):
    start=time.monotonic();initial=[root.index(i) for i in range(len(root))]
    cuts={((),initial[p[0]]) for p in panels}
    # Include first update branches for each distinct observed bigram.
    for p in panels:
        h=initial[p[0]]
        for c,r in enumerate(rows):cuts.add((((h,c),),r[initial[p[1]]]))
    rounds=0;deepest=0
    while time.monotonic()-start<cap:
        status,tab=model(rows,k,budget,cuts,max(.1,cap-(time.monotonic()-start)))
        rounds+=1
        if status!='yes':break
        new=set();failures=[]
        for p in panels:
            pos=initial.copy();path=set()
            for i,label in enumerate(p):
                h=pos[label]
                if h not in tab:
                    new.add((tuple(sorted(path)),h));failures.append(i);break
                c=tab[h];path.add((h,c));pos=[rows[c][z] for z in pos]
        if not new:return dict(status='fit',rounds=rounds,table=tab)
        assert new-cuts
        deepest=max(deepest,min(failures));cuts|=new
    else:status='unknown'
    return dict(status=status,rounds=rounds,cuts=len(cuts),witness_depth=deepest,wall=time.monotonic()-start)


def job(arg):
    seed,mode,skip,budget=arg;stream=rng(seed);rows=[shuffled(83,stream) for _ in range(3)]
    p=json.loads(SRC.read_bytes())['full']
    root=list(range(83)) if mode=='identity' else shuffled(83,stream)
    return (seed,mode,skip),check(rows,root,[r[skip:] for r in p.values()],60,budget,12)


def controls():
    import random
    pr=random.Random(20401);out=[]
    for _ in range(8):
        n=6;k=4;rows=[pr.sample(range(n),n) for j in range(3)]
        root=pr.sample(range(n),n);panels=[[pr.randrange(n) for _ in range(6)] for i in range(3)]
        if len(out)%2==0:
            while True:
                heads=pr.sample(range(n),k);tab={h:pr.randrange(3) for h in heads}
                if sum(rows[c][h] in heads for h,c in tab.items())<=2:break
            panels=[]
            for _ in range(3):
                d=root[:];tokens=[]
                for _ in range(6):
                    h=pr.choice(heads);tokens.append(d[h]);prev=d[:]
                    for i,j in enumerate(rows[tab[h]]):d[j]=prev[i]
                panels.append(tokens)
        found=False
        for heads in itertools.combinations(range(n),k):
            for cls in itertools.product(range(3),repeat=k):
                t=dict(zip(heads,cls))
                if sum(rows[c][h] in t for h,c in t.items())>2:continue
                ok=True
                for p in panels:
                    d=root.copy()
                    for y in p:
                        h=d.index(y)
                        if h not in t:ok=False;break
                        prev=d.copy()
                        for i,j in enumerate(rows[t[h]]):d[j]=prev[i]
                    if not ok:break
                if ok:found=True;break
            if found:break
        s=check(rows,root,panels,k,2,10)['status']
        assert s==('fit' if found else 'no')
        out.append(s)
    return out


if __name__=='__main__':
    oracle=controls()
    seeds=sorted(map(int,json.loads(PREV.read_bytes())['results']))
    # Blind to actual solver outcomes: first 16 in chronological order.
    jobs=list(itertools.product(seeds[:16],('identity','fourth'),(0,1),(2,)))
    with ProcessPoolExecutor(max_workers=12) as pool:
        out={str(k):v for k,v in pool.map(job,jobs)}
    print(Counter(r['status'] for r in out.values()),oracle,flush=True)
    rep=dict(results=out,controls=oracle,seed=20401,scope='First16 chronologically of N1390; common identity or fourth-shuffled initial deck, full raw0/raw1 nine panels; 60-head freely chosen layout, three seeded rows, at most two dangerous input pairs; no word/character ties. 12s/case, unknown is unresolved. All target exposed.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,PREV,HERE/'pair_seed_calendar.py',Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(rep,indent=1))
