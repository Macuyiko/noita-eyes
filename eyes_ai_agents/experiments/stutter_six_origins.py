"""Common branch at raw3, independent of how the main opening reached its fork."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
from pysat.solvers import Solver
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_opening_layouts import replay
from stutter_card18_joint import NAMES,KEY

BUDGET=10000


def solve(job):
    origin,control,stop,slot,relax,*modes=job
    bridge=bool(modes and modes[0])
    rows={n:list(ROWS[n]) for n in NAMES}
    if control:
        for i,n in enumerate(NAMES):rows[n][25:]=ROWS[NAMES[(i+1)%6]][25:]
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req)|{c for row in rows.values() for c in row[3:stop]}
    if bridge:used.update(ROWS['W1'][1:25])
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used and (c in req or not relax)]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    if slot is not None:cnf.append([x for x,z in dom[18] if z==slot])
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    roots={z:pool.id() for z in (range(83) if origin is None else [origin])}
    cnf.append(list(roots.values()))
    paths={():roots}
    for t in range(3,min(stop,max(map(len,rows.values())))):
        for row in rows.values():
            if t>=len(row):continue
            path=tuple(row[3:t+1])
            if path in paths:continue
            pred=paths[path[:-1]]
            succ={z:pool.id() for z in sorted({(A*k+b*DELTA)%83 for k in pred for b in (0,1)})}
            paths[path]=succ
            bit=pool.id()
            terms=dom.get(row[t],[])
            fixed=bool(terms) and len({z for _,z in terms})==1
            for k,phi in pred.items():
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    cnf.append([-phi,skip,succ[(A*k+b*DELTA)%83]])
                    if fixed:
                        cnf.append([-phi,skip,heads[b][(pow(A,t-1,83)*terms[0][1]+k)%83]])
                    elif not relax:
                        for x,z in terms:cnf.append([-phi,skip,-x,heads[b][(pow(A,t-1,83)*z+k)%83]])
    if bridge:
        assert origin is not None and not relax
        initials={}
        for b0 in (0,1):
            for b1 in (0,1):
                k2=(origin-b1*DELTA)*pow(A,-1,83)%83
                k1=(k2-b0*DELTA)*pow(A,-1,83)%83
                v=pool.id();initials[v]=k1
                for t,k,b in [(1,k1,b0),(2,k2,b1)]:
                    for x,z in dom[ROWS['W1'][t]]:
                        cnf.append([-v,-x,heads[b][(pow(A,t-1,83)*z+k)%83]])
        exactly(list(initials))
        allowed=[{origin}]
        for _ in range(22):allowed.append({(A*k+b*DELTA)%83 for k in allowed[-1] for b in (0,1)})
        after={END:pool.id()}
        cnf.append(list(after.values()))
        for t in reversed(range(3,25)):
            reachable={(k-b*DELTA)*pow(A,-1,83)%83 for k in after for b in (0,1)}&allowed[t-3]
            before={k:pool.id() for k in sorted(reachable)}
            exactly(list(before.values()))
            bit=pool.id()
            for k,phi in after.items():
                for b in (0,1):
                    prefix=[-phi,bit if not b else -bit]
                    prev=(k-b*DELTA)*pow(A,-1,83)%83
                    if prev not in before:cnf.append(prefix);continue
                    cnf.append(prefix+[before[prev]])
                    cnf.append([-before[prev],prefix[1],phi])
                    for x,z in dom[ROWS['W1'][t]]:
                        cnf.append(prefix+[-x,heads[b][(pow(A,t-1,83)*z+prev)%83]])
            after=before
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(20000 if bridge else BUDGET)
        ok=sat.solve_limited()
        res=dict(bridge=bridge,origin=origin,control=control,stop=stop,slot=slot,relax=relax,status='YES' if ok else 'NO' if ok is False else 'UNKNOWN')
        if ok:
            true=set(sat.get_model())
            k0=next(z for z,v in roots.items() if v in true)
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            q.update(zip(sorted(set(range(83))-q.keys()),sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((A*h+b*DELTA)%83 not in hs for h,b in hs.items())
            assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
            assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
            if not relax:
                for n,row in rows.items():
                    k=k0;bs=[]
                    for t,c in enumerate(row[3:stop],3):
                        h=(pow(A,t-1,83)*q[c]+k)%83
                        b=hs[h];bs.append(b)
                        k=(A*k+b*DELTA)%83
                    replay(row[3:stop],q,A,DELTA,k0,bs,3,hs)
            if bridge:
                k1=next(k for v,k in initials.items() if v in true)
                lengths={}
                for n,row in (ROWS|rows).items():
                    k=k1;bs=[]
                    for t,c in enumerate(row[1:],1):
                        h=(pow(A,t-1,83)*q[c]+k)%83
                        if h not in hs:break
                        bs.append(hs[h]);k=(A*k+hs[h]*DELTA)%83
                        if t==2:assert k==origin
                        if n=='W1' and t==24:assert k==END
                    replay(row[1:1+len(bs)],q,A,DELTA,k1,bs,1,hs)
                    assert len(bs)>={'W1':28,'E1':28,'E2':33}.get(n,stop-1)
                    lengths[n]=len(bs)
                res.update(start=k1,lengths=lengths)
            res.update(q=q,heads=hs,k0=k0)
        return res


if __name__=='__main__':
    q=KEY['q'];hs=KEY['heads'];k=KEY['start']
    for t in (1,2):
        b=hs[str((pow(A,t-1,83)*q[str(ROWS['W1'][t])]+k)%83)]
        k=(A*k+b*DELTA)%83
    jobs=[(k,False,25,None,False)]+[(s,c,26,None,False) for s in range(83) for c in (False,True)]
    jobs += [(None,c,140,slot,True) for slot in (7,26,43,47,69,70,73,76,78,81) for c in (False,True)]
    with ProcessPoolExecutor(max_workers=14) as pool:r=list(pool.map(solve,jobs))
    for relax in (False,True):
        print(relax,[Counter(x['status'] for x in r[1:] if x['relax']==relax and x['control']==c) for c in (False,True)])
    print('positive',r[0]['status'])
    files=[Path(__file__),CORPUS,HERE/'stutter_word_census.py',HERE/'stutter_card18_joint.py',HERE/'stutter_slot_support.py',HERE/'stutter_class_histories.py',HERE/'stutter_opening_layouts.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=r,coords='raw3:stop capped at each full panel length, six branches with common raw3 origin, chart and fork from N1734; control exchanges tails at raw25. Already exposed.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

