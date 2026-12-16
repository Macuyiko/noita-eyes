"""Common-origin SAT, partitioned by a phase-independent ending of the main word."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
from pysat.solvers import Solver
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_opening_layouts import replay
from stutter_card18_joint import NAMES
PRIOR=HERE/'stutter_all_start_census.json'


def run(job):
    w,control,stop=job
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    main=tuple(ROWS['W1'][1:25])
    k=END;known={main:k}
    for t in reversed(range(17,25)):
        b=(w>>(24-t))&1
        k=(k-b*DELTA)*pow(A,-1,83)%83
        req.setdefault(main[t-1],[]).append((pow(A,t-1,83),k,b))
        known[main[:t-1]]=k
    rows={n:list(v) for n,v in ROWS.items()}
    if control:
        for i,n in enumerate(NAMES):rows[n][25:]=ROWS[NAMES[(i+1)%6]][25:]
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req).union(*(r[1:stop] for r in rows.values()))
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    back=[{known[main[:16]]}]
    for _ in range(16):back.append({(k-b*DELTA)*pow(A,-1,83)%83 for k in back[-1] for b in (0,1)})
    back.reverse()
    phases={():{z:pool.id() for z in sorted(back[0])}}
    exactly(list(phases[()].values()))
    for t in range(1,stop):
        for row in rows.values():
            path=tuple(row[1:t+1])
            if path in phases:continue
            if 17<=t<=24 and path==main[:t]:
                phases[path]={known[path]:None}
                continue
            before=phases[path[:-1]]
            reachable={(A*k+b*DELTA)%83 for k in before for b in (0,1)}
            if t<=16 and path==main[:t]:reachable.intersection_update(back[t])
            after={k:pool.id() for k in sorted(reachable)}
            exactly(list(after.values()))
            phases[path]=after
            bit=pool.id()
            for k,phi in before.items():
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    prefix=([-phi] if phi is not None else [])+[skip]
                    dest=(A*k+b*DELTA)%83
                    if dest not in after:
                        cnf.append(prefix)
                        continue
                    var=after[dest]
                    cnf.append(prefix+[var])
                    if phi is not None:cnf.append([-var,skip,phi])
                    for x,z in dom[path[-1]]:
                        h=(pow(A,t-1,83)*z+k)%83
                        cnf.append(prefix+[-x,heads[b][h]])
            for z,var in after.items():
                for b in (0,1):
                    if (z-b*DELTA)*pow(A,-1,83)%83 not in before:cnf.append([-var,bit if b==0 else -bit])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(6000)
        ok=sat.solve_limited()
        res=dict(w=w,control=control,stop=stop,status='YES' if ok else 'NO' if ok is False else 'UNKNOWN')
        if ok:
            true=set(sat.get_model())
            start=next(z for z,v in phases[()].items() if v in true)
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            q.update(zip(sorted(set(range(83))-q.keys()),sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((A*h+b*DELTA)%83 not in hs for h,b in hs.items())
            assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
            assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
            lengths={}
            for n,row in rows.items():
                k=start;bits=[]
                for t,c in enumerate(row[1:],1):
                    h=(pow(A,t-1,83)*q[c]+k)%83
                    if h not in hs:break
                    bits.append(hs[h]);k=(A*k+hs[h]*DELTA)%83
                    if n=='W1' and 16<=t<=24:assert k==known[main[:t]]
                replay(row[1:1+len(bits)],q,A,DELTA,start,bits,1,hs)
                assert len(bits)>=max(stop-1,{'W1':28,'E1':28,'E2':33}.get(n,0))
                lengths[n]=len(bits)
            res.update(q=q,heads=hs,start=start,lengths=lengths)
        return res


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    counts=Counter(w&255 for row in data['words'] for w in row)
    previous=HERE/'stutter_word_census.json'
    known=int(json.loads(previous.read_bytes())['known'][-8:],2)
    jobs=[(known,False,25)]+[(w,c,26) for w in sorted(counts) for c in (False,True)]
    with ProcessPoolExecutor(max_workers=14) as pool:r=list(pool.map(run,jobs))
    print(r[0]['status'])
    for c in (False,True):
        rs=[x for x in r[1:] if x['control']==c]
        print(c,Counter(x['status'] for x in rs),sum(counts[x['w']] for x in rs if x['status']=='NO'))
    paths=[Path(__file__),PRIOR,CORPUS,previous,HERE/'stutter_word_census.py',HERE/'stutter_slot_support.py',HERE/'stutter_class_histories.py',HERE/'stutter_fork_cubes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=r,coords='raw1:26 shared start all panels, N1734 fork; control cyclically exchanges six continuations at raw25. Previously exposed.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))
