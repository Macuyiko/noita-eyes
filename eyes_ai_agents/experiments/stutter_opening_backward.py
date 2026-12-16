"""Sound backward opening screen using card coordinates forced by each fork."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import random

from stutter_fork_cubes import CORPUS, ROWS, chart, fork, graph_screen

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_fork_cubes.json'
CAP=20000


def mark(state,h,b,a,d):
    heads,ones,blocked=state
    bit=1<<h
    dest=1<<((a*h+b*d)%83)
    if blocked&bit or (heads&bit and bool(ones&bit)!=b) or dest&(heads|bit):
        return None
    return heads|bit,ones|(bit if b else 0),blocked|dest


def propagate(options,req,a,d):
    fixed={}
    state=(0,0,0)
    while True:
        any_change=False
        occupied=set(fixed.values())
        for choices in options:
            if not choices or next(iter(choices[0])) in fixed:
                continue
            live=[]
            for opt in choices:
                if occupied.intersection(opt.values()):
                    continue
                ext=state
                for c,z in opt.items():
                    for p,k,b in req.get(c,()):
                        ext=mark(ext,(p*z+k)%83,b,a,d)
                        if ext is None:break
                    if ext is None:break
                if ext is not None:live.append((opt,ext))
            assert live, 'N1726 fork known feasible'
            if len(live)==1:
                opt,state=live[0]
                fixed.update(opt)
                occupied.update(opt.values())
                any_change=True
        if not any_change:return fixed,state


def backwards(symbols,q,state,a,d,k):
    inv=pow(a,-1,83)
    n=0
    def visit(t,k,state):
        nonlocal n
        if t==0:return True
        n+=1
        if n>CAP:return None
        z=q.get(symbols[t-1])
        for b in (0,1):
            prev=(k-b*d)*inv%83
            ext=state if z is None else mark(state,(pow(a,t-1,83)*z+prev)%83,b,a,d)
            if ext is not None:
                result=visit(t-1,prev,ext)
                if result is not False:return result
        return False
    return visit(len(symbols),k,state),n


def run(job):
    (a,D,signs),forks=job
    j=2 if a==19 else 1
    d=-D*pow(a,24+j,83)*pow(sum(a**i for i in range(j)),-1,83)%83
    ms,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(ms)),dict(enumerate(tr)),83)
    options=[[{c:(m*z+k)%83 for c,(m,k) in comp['forms'].items()} for z,_ in comp['choices']] for comp in sc['components']]
    used=set(ROWS['W1'][25:29]+ROWS['E1'][25:29]+ROWS['E2'][25:34])
    options.extend([{c:z} for z in range(83)] for c in sc['unused'] if c in used)
    options.sort(key=len)
    opening=ROWS['W1'][1:25]
    assert opening==ROWS['E1'][1:25]==ROWS['E2'][1:25]
    records=[]
    for mid,word,k in forks:
        k2,req=fork(a,d,j,mid,[int(b) for b in word])
        assert k==k2
        fixed,state=propagate(options,req,a,d)
        decisions=[backwards(seq,fixed,state,a,d,k) for seq in (opening[offset:]+opening[:offset] for offset in range(24))]
        records.append([mid,word,k,len(fixed),decisions])
    return records


def plants():
    rng=random.Random(1730)
    for i in range(60):
        a=rng.choice([19,3,7]);d=rng.randrange(1,83)
        hs={}
        state=(0,0,0)
        for h in rng.sample(range(83),83):
            b=rng.randrange(2)
            ext=mark(state,h,b,a,d)
            if ext is not None:
                state=ext
                hs[h]=b
        k=rng.randrange(83)
        deck=rng.sample(range(83),83)
        q={c:z for z,c in enumerate(deck)}
        symbols=[]
        for t in range(1,25):
            h=rng.choice(list(hs))
            symbols.append(deck[(h-k)*pow(a,1-t,83)%83])
            k=(a*k+hs[h]*d)%83
        # Computing with the true full head set is a stronger positive check.
        assert backwards(symbols,q,state,a,d,k)[0] is True


if __name__=='__main__':
    plants()
    data=json.loads(PRIOR.read_bytes())
    with ProcessPoolExecutor(max_workers=10) as p:
        records=list(p.map(run,zip(data['cases'],data['forks'])))
    print([Counter(r[4][s][0] for rr in records for r in rr) for s in range(24)])
    files=[Path(__file__),CORPUS,PRIOR,HERE/'stutter_fork_cubes.py',HERE/'stutter_class_histories.py',HERE/'affine_stutter_repeats.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,cases=data['cases'],plants=60,cap=CAP,coords='raw1:25 shared E1/W1/E2, free phase at raw1; all 23 cyclic displacements; exploratory after half-rotation',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

