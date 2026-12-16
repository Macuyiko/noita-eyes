"""Refit chart coordinates across the simultaneous six-panel raw25 extension."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
import hashlib
import json
from pysat.solvers import Solver
from stutter_opening_layouts import CORPUS,ROWS,chart,fork,graph_screen,replay
from stutter_slot_support import build,supported
from stutter_start_phases import REC

HERE=Path(__file__).parent
PRIOR=HERE/'stutter_start_phases.json'
KEY=next(r for r in json.loads(PRIOR.read_bytes())['records'] if r['status']=='YES' and r['stop']==25)
NAMES=('W2','E3','W3','E4','W4','E5')
ALL=(1<<len(NAMES))-1


def run(job):
    hold,stop,mask,control,*optional=job
    active=optional[0] if optional else ALL
    a,D,signs=REC['case']
    mid,word,end=REC['history']
    j=1
    d=-D*pow(a,25,83)%83
    _,req=fork(a,d,j,mid,list(map(int,word)))
    q0={int(c):z for c,z in KEY['q'].items()}
    old={int(h):b for h,b in KEY['heads'].items()}
    rows={n:list(v) for n,v in ROWS.items()}
    if control:
        for i,n in enumerate(NAMES):rows[n][25:]=ROWS[NAMES[(i+1)%6]][25:]
    # A shared ciphertext prefix has one phase. Every frozen prefix read
    # supplies a chart restriction even if some other panel shares that path.
    known={():KEY['start']}
    caps={}
    for n,row in rows.items():
        fixed=max(hold,0) if n in NAMES or hold<0 else 24
        caps[n]=stop if n in NAMES and mask&(1<<NAMES.index(n)) else 25
        k=KEY['start']
        for t in range(1,fixed+1):
            p=pow(a,t-1,83)
            c=row[t];b=old[(p*q0[c]+k)%83]
            cond=(p,k,b)
            if cond not in req.setdefault(c,[]):req[c].append(cond)
            k=(a*k+b*d)%83
            known[tuple(row[1:t+1])]=k
        if n=='W1' and fixed==24:assert k==end
    for i,n in enumerate(NAMES):
        if not (active>>i)&1:caps[n]=1
    if len(optional)>1:caps.update(optional[1])
    maps,tr=chart(ROWS,a,D,signs)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    used=set(req).union(*(r[1:caps[n]] for n,r in rows.items()))
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,a,d)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    phases={path:{k:None} for path,k in known.items()}
    for t in range(1,max(caps.values())):
        for n,row in rows.items():
            if t>=caps[n]:continue
            path=tuple(row[1:t+1])
            if path in phases:continue
            before=phases[path[:-1]]
            after={k:pool.id() for k in sorted({(a*k+b*d)%83 for k in before for b in (0,1)})}
            exactly(list(after.values()))
            phases[path]=after
            bit=pool.id()
            for k,phi in before.items():
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    prefix=([-phi] if phi is not None else [])+[skip]
                    target=after[(a*k+b*d)%83]
                    cnf.append(prefix+[target])
                    if phi is not None:cnf.append([-target,skip,phi])
                    for x,z in dom[path[-1]]:
                        if x in live:cnf.append(prefix+[-x,heads[b][(pow(a,t-1,83)*z+k)%83]])
    if hold<0:
        main=tuple(rows['W1'][1:25])
        cnf.append([phases[main][end]])
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        sat.conf_budget(30000)
        ok=sat.solve_limited()
        res=dict(active=active,hold=hold,stop=stop,mask=mask,control=control,status='YES' if ok else 'NO' if ok is False else 'UNKNOWN')
        if ok:
            true=set(sat.get_model())
            q={c:z for x,vs in choices if x in true for c,z in vs.items()}
            missing=sorted(set(range(83))-q.keys())
            q.update(zip(missing,sorted(set(range(83))-set(q.values())),strict=True))
            hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
            assert all((a*h+b*d)%83 not in hs for h,b in hs.items())
            assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
            assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
            length={}
            for n,row in rows.items():
                k=KEY['start'];bits=[]
                for t,c in enumerate(row[1:],1):
                    h=(pow(a,t-1,83)*q[c]+k)%83
                    if h not in hs:break
                    bits.append(hs[h])
                    k=(a*k+bits[-1]*d)%83
                replay(row[1:1+len(bits)],q,a,d,KEY['start'],bits,1,hs)
                assert len(bits)>=max(caps[n]-1,{'W1':28,'E1':28,'E2':33}.get(n,0))
                length[n]=len(bits)
            res.update(q=q,heads=hs,length=length)
        return res


if __name__=='__main__':
    triple=sum(1<<NAMES.index(n) for n in ('E4','W3','E5'))
    jobs=[(24,26,m,c) for m in range(64) for c in (False,True)]
    jobs += [(hold,stop,m,c) for hold in (20,16,12,0) for stop,m in [(26,triple),(26,ALL),(30,ALL),(34,ALL)] for c in (False,True)]
    jobs += [(0,26,m,False) for m in range(64) if m not in (ALL,triple)]
    jobs += [(-1,26,m,c) for m in (0,4,32,triple,ALL) for c in (False,True)]
    jobs += [(0,26,m,False,active) for m in (4,32) for active in range(1,63) if active&m]
    with ProcessPoolExecutor(max_workers=10) as pool:rs=list(pool.map(run,jobs))
    print([(r['hold'],r['stop'],r['mask'],r['status']) for r in rs if not r['control'] and r['mask'] in (ALL,triple)])
    for c in (False,True):
        bad={r['mask'] for r in rs if r['hold']==24 and r['control']==c and r['status']=='NO'}
        print(c,[m for m in sorted(bad) if all((m^(1<<i)) not in bad for i in range(6) if m&(1<<i))])
    # Monotonicity in the number of W2/E3 observations gives the exact
    # Pareto frontier by walking the boundary of the 25 by 25 grid.
    boundaries={}
    for mask,active in [(4,7),(32,55)]:
        limit=24
        lower=[]
        for w in range(25):
            while limit>=0:
                test=run((0,26,mask,False,active,{'W2':w+1,'E3':limit+1}))
                assert test['status']!='UNKNOWN'
                if test['status']=='YES':break
                limit-=1
            if limit<24 and (not lower or limit+1<lower[-1][1]):
                lower.append([w,limit+1])
        boundaries[mask]=lower
    print(boundaries)
    files=[Path(__file__),CORPUS,PRIOR,HERE/'stutter_start_phases.py',HERE/'stutter_slot_support.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_opening_layouts.py',HERE/'stutter_class_histories.py',HERE/'stutter_opening_layouts.json']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(boundaries=boundaries,records=rs,panels=NAMES,coords='raw1:25 all, selected six panels extend to stop exclusive, fork fixed as N1734; retrospective',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))



